#!/usr/bin/env python3
"""检查正文图片在微信移动端 3 倍屏下的清晰度预算。"""

from __future__ import annotations

import argparse
import base64
import io
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image


WECHAT_STATIC_MAX_WIDTH = 1080
WECHAT_GIF_MAX_WIDTH = 640
MOBILE_CONTENT_WIDTH = 350
TARGET_DEVICE_PIXEL_RATIO = 3
MIN_GIF_FPS = 12
SMALL_INLINE_WIDTH = 80


@dataclass
class Asset:
    alt: str
    width: int
    height: int
    frames: int
    fps: float | None
    display_width: float
    source: str


def css_width(style: str, natural_width: int) -> float:
    declarations = {}
    for item in style.split(";"):
        if ":" not in item:
            continue
        key, value = item.split(":", 1)
        declarations[key.strip().lower()] = value.strip()
    value = declarations.get("width", "")
    match = re.fullmatch(r"([0-9.]+)px", value, re.I)
    if match:
        return float(match.group(1))
    if value.strip().lower() in {"100%", "auto"}:
        return float(min(natural_width, MOBILE_CONTENT_WIDTH))
    return float(min(natural_width, MOBILE_CONTENT_WIDTH))


def load_image(source: str, file_dir: Path) -> tuple[Image.Image, bytes] | None:
    if source.startswith("data:"):
        match = re.fullmatch(
            r"data:image/(?:png|jpeg|gif|webp);base64,([a-zA-Z0-9+/=\s]+)",
            source,
            re.I,
        )
        if not match:
            return None
        try:
            raw = base64.b64decode(re.sub(r"\s+", "", match.group(1)), validate=True)
            image = Image.open(io.BytesIO(raw))
            image.load()
            return image, raw
        except Exception:
            return None
    if re.match(r"^https?://", source, re.I) or source.startswith("#"):
        return None
    path = (file_dir / source).resolve()
    if not path.is_file():
        return None
    try:
        image = Image.open(path)
        image.load()
        return image, path.read_bytes()
    except Exception:
        return None


def gif_fps(image: Image.Image) -> float | None:
    frames = getattr(image, "n_frames", 1)
    if frames <= 1:
        return None
    durations = []
    for index in range(frames):
        image.seek(index)
        duration = image.info.get("duration")
        if isinstance(duration, int) and duration > 0:
            durations.append(duration)
    if not durations:
        return None
    return 1000 / (sum(durations) / len(durations))


def inspect_html(path: Path) -> tuple[list[Asset], list[str]]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    assets: list[Asset] = []
    skipped: list[str] = []
    for image_node in soup.find_all("img"):
        source = image_node.get("src", "")
        loaded = load_image(source, path.parent)
        if loaded is None:
            if source:
                skipped.append(image_node.get("alt") or source[:80])
            continue
        image, _ = loaded
        width, height = image.size
        display_width = css_width(image_node.get("style", ""), width)
        assets.append(
            Asset(
                alt=image_node.get("alt") or "未命名图片",
                width=width,
                height=height,
                frames=getattr(image, "n_frames", 1),
                fps=gif_fps(image),
                display_width=display_width,
                source=source,
            )
        )
    return assets, skipped


def audit(asset: Asset) -> list[str]:
    if asset.display_width <= SMALL_INLINE_WIDTH:
        return []
    issues: list[str] = []
    if asset.frames > 1:
        served_width = min(asset.width, WECHAT_GIF_MAX_WIDTH)
        effective_ratio = served_width / max(asset.display_width, 1)
        if asset.width > WECHAT_GIF_MAX_WIDTH:
            issues.append(
                f"{asset.alt}：本地 GIF 宽 {asset.width}px，公众号实测会压到 "
                f"{WECHAT_GIF_MAX_WIDTH}px"
            )
        if effective_ratio < 2:
            issues.append(
                f"{asset.alt}：GIF 在手机约 {asset.display_width:.0f}px 宽显示，"
                f"按微信 {WECHAT_GIF_MAX_WIDTH}px 上限计算仅约 "
                f"{effective_ratio:.2f}×，低于 2× 可用线"
            )
        if asset.fps is not None and asset.fps < MIN_GIF_FPS:
            issues.append(
                f"{asset.alt}：GIF 仅约 {asset.fps:.1f} fps，建议至少 "
                f"{MIN_GIF_FPS} fps"
            )
        return issues

    required_width = min(
        WECHAT_STATIC_MAX_WIDTH,
        round(asset.display_width * TARGET_DEVICE_PIXEL_RATIO),
    )
    effective_ratio = min(asset.width, WECHAT_STATIC_MAX_WIDTH) / max(
        asset.display_width, 1
    )
    if asset.width < required_width:
        issues.append(
            f"{asset.alt}：本地静态图宽 {asset.width}px，手机约 "
            f"{asset.display_width:.0f}px 宽显示，至少需要 {required_width}px；"
            f"当前仅约 {effective_ratio:.2f}×"
        )
    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="发现问题时返回非零状态，适合保存微信草稿前执行",
    )
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error("找不到 HTML 文件")
    assets, skipped = inspect_html(args.file)
    if not assets:
        parser.error("没有找到可检查的本地图片或 data URI")
    issues = [issue for asset in assets for issue in audit(asset)]
    gif_count = sum(asset.frames > 1 for asset in assets)
    distinct_issues = list(dict.fromkeys(issues))
    print(
        f"检查：{len(assets)} 张可读取图片，其中 {gif_count} 个 GIF；"
        f"{len(distinct_issues)} 个清晰度风险"
    )
    for issue in distinct_issues:
        print(f"提醒：{issue}")
    if skipped:
        print(f"跳过：{len(skipped)} 张网络图片或无法读取的图片")
    if not distinct_issues:
        print("图片清晰度预算通过。")
    if args.strict and distinct_issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
