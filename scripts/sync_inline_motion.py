#!/usr/bin/env python3
"""将 assets/inline-motion 中的命名动画同步到示例 HTML。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "assets" / "inline-motion"
EXAMPLES = (
    ROOT / "examples" / "inline-semantic-animation.html",
    ROOT / "examples" / "inline-motion-lab.html",
    ROOT / "examples" / "dingdang-gzh_示例.html",
)
MOTION_SVG = re.compile(
    r'<svg\b[^>]*\bdata-inline-motion="(?P<name>[^"]+)"[^>]*>.*?</svg>',
    re.S,
)


def sync(check: bool = False) -> list[str]:
    problems: list[str] = []
    assets = {
        path.stem: path.read_text(encoding="utf-8").strip()
        for path in sorted(ASSET_DIR.glob("*.svg"))
    }
    for example in EXAMPLES:
        original = example.read_text(encoding="utf-8")

        def replace(match: re.Match[str]) -> str:
            name = match.group("name")
            if name not in assets:
                problems.append(f"{example.name}: 缺少 assets/inline-motion/{name}.svg")
                return match.group(0)
            return assets[name]

        updated = MOTION_SVG.sub(replace, original)
        if updated == original:
            continue
        if check:
            problems.append(f"{example.name}: 与 assets/inline-motion 不同步")
        else:
            example.write_text(updated, encoding="utf-8")
            print(f"已同步：{example}")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查，不写文件")
    args = parser.parse_args()
    problems = sync(check=args.check)
    for problem in problems:
        print(f"错误：{problem}", file=sys.stderr)
    if problems:
        raise SystemExit(1)
    if args.check:
        print("行内动画资产与示例一致。")


if __name__ == "__main__":
    main()
