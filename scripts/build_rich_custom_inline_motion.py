#!/usr/bin/env python3
"""把参考源码的高密度动作编排迁移为公众号定制案例。"""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "assets" / "reference-inline-motion"
OUTPUT = ROOT / "assets" / "custom-inline-motion"

MAPPINGS = {
    "custom-prompt-to-timeline.svg": "reference-02-editing-cards-a.svg",
    "custom-voice-cut.svg": "reference-07-jianying.svg",
    "custom-split-versions.svg": "reference-08-repeat-cut.svg",
    "custom-fill-footage.svg": "reference-09-fill-footage.svg",
    "custom-cat-storybook.svg": "reference-06-gift-box.svg",
    "custom-source-to-publish.svg": "reference-05-open-source-machine.svg",
}


def build(name: str, source_name: str) -> str:
    source = (REFERENCE / source_name).read_text(encoding="utf-8").strip()
    root_match = re.match(r"<svg\b[^>]*>", source)
    if not root_match:
        raise ValueError(f"无法解析 SVG 根节点：{source_name}")
    opening = root_match.group(0)
    width_match = re.search(r'\bwidth="([0-9.]+)"', opening)
    height_match = re.search(r'\bheight="([0-9.]+)"', opening)
    if not width_match or not height_match:
        raise ValueError(f"参考 SVG 缺少宽高：{source_name}")
    source_width = float(width_match.group(1))
    source_height = float(height_match.group(1))
    target_height = 28
    target_width = round(source_width * target_height / source_height, 2)
    opening = re.sub(r'\bwidth="[0-9.]+"', f'width="{target_width:g}"', opening, count=1)
    opening = re.sub(r'\bheight="[0-9.]+"', 'height="28"', opening, count=1)
    opening = re.sub(
        r'\bstyle="[^"]*"',
        'style="display:inline-block;vertical-align:-7px;overflow:visible;margin:0 2px"',
        opening,
        count=1,
    )
    opening = re.sub(r'\s+role="[^"]*"', '', opening, count=1)
    opening = re.sub(r'\s+aria-label="[^"]*"', '', opening, count=1)
    opening = opening.replace(
        ">",
        f' aria-hidden="true" data-inline-motion="{Path(name).stem}">',
        1,
    )
    body = source[root_match.end():].rsplit("</svg>", 1)[0]
    body = body.replace('dur="4.4s"', 'dur="7.2s"').replace('dur="6s"', 'dur="7.2s"')
    fade = (
        '<g opacity="0" data-inline-loop-fade="true">'
        '<animate attributeName="opacity" values="0;0;1;1;0;0" '
        'keyTimes="0;.01;.05;.94;.98;1" dur="7.2s" repeatCount="indefinite"/>'
    )
    return f"{opening}{fade}{body}</g></svg>"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, source_name in MAPPINGS.items():
        (OUTPUT / name).write_text(build(name, source_name), encoding="utf-8")
        print(f"已生成高密度定制动画：{OUTPUT / name}")


if __name__ == "__main__":
    main()
