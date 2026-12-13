#!/usr/bin/env python3
"""生成文章末尾猫咪头像分隔图；进入微信后须上传并核验。"""

import argparse
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "mascot"
PIXEL_ASSETS = ASSETS / "pixel-cat"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("png", "svg", "gif"), default="png", help="默认静态头像 PNG；保留旧版像素动效选项")
    parser.add_argument("--size", type=int, default=120, help="显示宽度，默认 120px；高度按原图比例")
    parser.add_argument("--save", type=Path, help="保存片段；不指定时打印到标准输出")
    args = parser.parse_args()
    if not 24 <= args.size <= 256:
        parser.error("尺寸须在 24–256px 之间")
    style = f"display:block;width:{args.size}px;height:auto;margin:0 auto;"
    square_style = f"display:block;width:{args.size}px;height:{args.size}px;margin:0 auto;"
    if args.format == "png":
        data = (ASSETS / "mascot-divider-head.png").read_bytes()
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            parser.error("猫咪分隔素材不是有效 PNG")
        encoded = base64.b64encode(data).decode("ascii")
        visual = (f'<img src="data:image/png;base64,{encoded}" alt="微笑的围巾三花猫头像" '
                  f'style="{style}">')
        note = "进入微信草稿时仍需上传 PNG 并检查显示效果"
    elif args.format == "svg":
        svg = (PIXEL_ASSETS / "pixel-cat-smile-head.svg").read_text(encoding="utf-8").strip()
        if not svg.startswith("<svg ") or 'viewBox="0 0 84 84"' not in svg:
            parser.error("猫咪分隔图不是预期的 SVG")
        visual = svg.replace("<svg ", f'<svg style="{square_style}" ', 1)
        note = "进入微信草稿后仍需检查 SVG 与动画是否保留"
    else:
        data = (PIXEL_ASSETS / "pixel-cat-smile-head.gif").read_bytes()
        if not data.startswith((b"GIF87a", b"GIF89a")):
            parser.error("猫咪分隔素材不是有效 GIF")
        encoded = base64.b64encode(data).decode("ascii")
        visual = (f'<img src="data:image/gif;base64,{encoded}" alt="微笑摇头的像素猫" '
                  f'style="{square_style}">')
        note = "进入微信草稿时仍需上传 GIF 并核验动画"
    caption = ('<p style="margin:8px 0 0;font-size:12px;line-height:1.6;color:#7A7A8C;text-align:center;">'
               '<span leaf="">人造人十号 · 你的AI学习搭子</span></p>')
    fragment = f'<section style="margin:28px 0 20px;padding-bottom:12px;text-align:center;line-height:0;">{visual}{caption}</section>'
    if args.save:
        if args.save.exists():
            parser.error("输出已存在，避免覆盖")
        args.save.write_text(fragment + "\n", encoding="utf-8")
        print(f"已生成 {args.save}；{note}。")
    else:
        print(fragment)


if __name__ == "__main__":
    main()
