#!/usr/bin/env python3
"""生成与已发表文章一致的章节编号图片 HTML（01–30）。"""

from __future__ import annotations

import argparse
import base64
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, help="章节序号，1–30")
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    if not 1 <= args.number <= 30:
        parser.error("内置编号范围为 1–30")
    label = f"{args.number:02}"
    image = ROOT / "assets" / "chapter-numbers" / f"{label}.png"
    with Image.open(image) as source:
        width, height = round(source.width / 3, 1), round(source.height / 3, 1)
    data = base64.b64encode(image.read_bytes()).decode("ascii")
    fragment = (f'<img alt="{label}" src="data:image/png;base64,{data}" '
                f'style="width:{width}px;height:{height}px;display:block;">')
    if args.save:
        if args.save.exists():
            parser.error("输出已存在，避免覆盖")
        args.save.write_text(fragment + "\n", encoding="utf-8")
        print(f"已生成 {args.save}；进入微信草稿后仍需确认上传。")
    else:
        print(fragment)


if __name__ == "__main__":
    main()
