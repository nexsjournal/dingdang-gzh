#!/usr/bin/env python3
"""生成固定顶部横幅的本地 HTML 片段；进入微信后须验证。"""

import argparse
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("svg", "gif"), default="svg", help="默认原生 SVG；不兼容时可选 GIF")
    parser.add_argument("--save", type=Path, help="保存片段；不指定时打印到标准输出")
    args = parser.parse_args()
    if args.format == "svg":
        svg = (ROOT / "assets" / "article-header.svg").read_text(encoding="utf-8").strip()
        if not svg.startswith("<svg ") or "viewBox=\"0 0 800 128\"" not in svg:
            parser.error("顶部素材不是预期的 SVG 横幅")
        visual = svg.replace("<svg ", '<svg style="display:block;width:100%;height:auto;" ', 1)
        note = "进入微信草稿后仍需检查 SVG 与动画是否保留"
    else:
        data = (ROOT / "assets" / "article-header-pixel.gif").read_bytes()
        if not data.startswith((b"GIF87a", b"GIF89a")):
            parser.error("顶部素材不是有效 GIF")
        encoded = base64.b64encode(data).decode("ascii")
        visual = (f'<img src="data:image/gif;base64,{encoded}" alt="你的AI学习搭子" '
                  'style="display:block;width:100%;height:auto;">')
        note = "进入微信草稿时仍需上传 GIF 并核验动画"
    fragment = f'<section style="margin:0 0 14px;">{visual}</section>'
    if args.save:
        if args.save.exists():
            parser.error("输出已存在，避免覆盖")
        args.save.write_text(fragment + "\n", encoding="utf-8")
        print(f"已生成 {args.save}；{note}。")
    else:
        print(fragment)


if __name__ == "__main__":
    main()
