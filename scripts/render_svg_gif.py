#!/usr/bin/env python3
"""逐帧渲染 SVG/SMIL 为完整 GIF，保留猫咪等内部图片图层。"""

from __future__ import annotations

import argparse
import base64
import io
import mimetypes
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)
RASTER_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}


def prepare_svg(path: Path) -> tuple[str, float, float]:
    source = path.read_text(encoding="utf-8")
    if re.search(r"<!DOCTYPE|<!ENTITY|@keyframes", source, re.I):
        raise ValueError("不支持 DTD、实体或 CSS keyframes；请改为自包含的 SVG/SMIL")
    root = ET.fromstring(source)
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise ValueError("文件根节点不是 SVG")
    viewbox = root.get("viewBox", "").replace(",", " ").split()
    if len(viewbox) == 4:
        width, height = float(viewbox[2]), float(viewbox[3])
    else:
        width = float(re.sub(r"px$", "", root.get("width", "0")))
        height = float(re.sub(r"px$", "", root.get("height", "0")))
    if width <= 0 or height <= 0:
        raise ValueError("SVG 需要有效的 viewBox 或像素宽高")
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1].lower()
        if tag in {"script", "foreignobject", "iframe"}:
            raise ValueError(f"不允许 <{tag}> 元素")
        if tag == "style" and re.search(r"@import|url\s*\(\s*['\"]?(?!#)", node.text or "", re.I):
            raise ValueError("CSS 引用了外部资源")
        for key, value in list(node.attrib.items()):
            local = key.rsplit("}", 1)[-1].lower()
            if local.startswith("on") or re.search(r"url\s*\(\s*['\"]?(?!#)", value, re.I):
                raise ValueError("不允许事件属性或外部资源")
            if local not in {"href", "src"} or value.startswith("#"):
                continue
            if tag != "image":
                raise ValueError(f"不允许非图片外链：{value[:100]}")
            if value.startswith("data:"):
                match = re.fullmatch(r"data:(image/(?:png|jpeg|gif|webp));base64,([A-Za-z0-9+/=\s]+)", value, re.I)
                if not match:
                    raise ValueError("图片 data URI 格式不受支持")
                raw = base64.b64decode(re.sub(r"\s+", "", match.group(2)), validate=True)
            else:
                if ":" in value or value.startswith("//") or "?" in value or "#" in value:
                    raise ValueError(f"不允许网络或带参数的图片引用：{value[:100]}")
                image_path = (path.parent / value).resolve()
                mime = mimetypes.guess_type(image_path.name)[0]
                if mime not in RASTER_TYPES:
                    raise ValueError(f"不支持的图片类型：{image_path.name}")
                raw = image_path.read_bytes()
                node.set(key, f"data:{mime};base64," + base64.b64encode(raw).decode("ascii"))
            with Image.open(io.BytesIO(raw)) as image:
                image.load()
    return ET.tostring(root, encoding="unicode"), width, height


def chromium_path(explicit: str | None) -> str | None:
    if explicit:
        return explicit
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("chromium"), shutil.which("chromium-browser"), shutil.which("google-chrome"),
    ]
    return next((path for path in candidates if path and Path(path).is_file()), None)


def render(src: Path, out: Path, duration: float, fps: int, width: int, browser_path: str | None) -> tuple[int, int]:
    from playwright.sync_api import sync_playwright

    svg, source_w, source_h = prepare_svg(src)
    height = max(1, round(width * source_h / source_w))
    if height > 2400:
        raise ValueError("输出高度超过 2400px，请降低 --width")
    count = max(2, round(duration * fps))
    frames = []
    with sync_playwright() as playwright:
        kwargs = {"headless": True}
        if browser_path:
            kwargs["executable_path"] = browser_path
        browser = playwright.chromium.launch(**kwargs)
        try:
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.route("**/*", lambda route: route.abort())
            page.set_content('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff;overflow:hidden}</style>' + svg)
            page.evaluate("""async ({width,height}) => {
                const svg = document.querySelector('svg');
                svg.setAttribute('style', `display:block;width:${width}px;height:${height}px;max-width:none`);
                svg.pauseAnimations();
                const refs = [...svg.querySelectorAll('image')].map(n => n.getAttribute('href') || n.getAttributeNS('http://www.w3.org/1999/xlink','href')).filter(Boolean);
                await Promise.all(refs.map(src => new Promise((resolve,reject) => { const image = new Image(); image.onload = resolve; image.onerror = reject; image.src = src; })));
                if (document.fonts) await document.fonts.ready;
            }""", {"width": width, "height": height})
            for index in range(count):
                page.evaluate("t => document.querySelector('svg').setCurrentTime(t)", index / fps)
                png = page.screenshot(type="png", animations="allow")
                with Image.open(io.BytesIO(png)) as image:
                    frames.append(image.convert("RGB"))
        finally:
            browser.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    # GIF 以 10ms 为单位；分散舍入误差，避免多帧累积导致循环时间明显偏长。
    durations = [(round((i + 1) * 100 / fps) - round(i * 100 / fps)) * 10 for i in range(count)]
    frames[0].save(out, format="GIF", save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=True, disposal=2)
    with Image.open(out) as result:
        return getattr(result, "n_frames", 1), out.stat().st_size


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("-o", "--out", required=True, type=Path)
    parser.add_argument("--duration", type=float, default=6)
    parser.add_argument("--fps", type=int, default=12)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--browser", help="Chromium / Chrome 可执行文件路径")
    args = parser.parse_args()
    if not args.svg.is_file():
        parser.error("找不到 SVG 源文件")
    if args.out.exists():
        parser.error("输出文件已存在，避免覆盖")
    if args.out.suffix.lower() != ".gif":
        parser.error("输出文件必须使用 .gif 扩展名")
    if not (0 < args.duration <= 60 and 1 <= args.fps <= 30 and 100 <= args.width <= 1800 and 2 <= args.duration * args.fps <= 600):
        parser.error("参数超出范围：时长 0–60 秒，帧率 1–30，宽度 100–1800，共 2–600 帧")
    try:
        frames, size = render(args.svg, args.out, args.duration, args.fps, args.width, chromium_path(args.browser))
    except Exception as exc:
        print(f"SVG 转 GIF 失败：{type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"已生成 {args.out}：{frames} 帧，{size / 1024:.0f} KB。请检查各阶段及微信草稿显示。")
    if args.width > 640:
        print(
            "提醒：公众号实测会把 GIF 宽度压到 640px。超过 640px 的源图不会提高"
            "线上清晰度，请按 640px 的移动端画布核对字号和细节。",
            file=sys.stderr,
        )
    if frames < 2:
        print("警告：输出只有一帧，请确认源 SVG 含动画。", file=sys.stderr)


if __name__ == "__main__":
    main()
