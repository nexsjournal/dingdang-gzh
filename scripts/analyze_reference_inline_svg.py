#!/usr/bin/env python3
"""分析用户提供的参考行内 SVG 的结构、节奏和配色。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def analyze(path: Path) -> dict[str, object]:
    root = ET.parse(path).getroot()
    animations = [
        node
        for node in root.iter()
        if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
    ]
    transforms = [
        node
        for node in animations
        if node.tag.rsplit("}", 1)[-1] == "animateTransform"
    ]
    key_times = [
        value
        for node in animations
        for value in (node.get("keyTimes") or "").split(";")
        if value
    ]
    colors = sorted(
        {
            value
            for node in root.iter()
            for attribute, value in node.attrib.items()
            if attribute in {"fill", "stroke"} and value.startswith("#")
        }
    )
    return {
        "file": str(path),
        "width": root.get("width"),
        "height": root.get("height"),
        "viewBox": root.get("viewBox"),
        "ariaLabel": root.get("aria-label"),
        "animationNodes": len(animations),
        "animateTransformNodes": len(transforms),
        "durations": sorted({node.get("dur") for node in animations if node.get("dur")}),
        "beginOffsets": sorted({node.get("begin") for node in animations if node.get("begin")}),
        "animatedAttributes": sorted({node.get("attributeName") for node in animations}),
        "keyTimeCount": len(key_times),
        "colors": colors,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory",
        type=Path,
        nargs="?",
        default=Path(__file__).resolve().parent.parent / "assets" / "reference-inline-motion",
    )
    args = parser.parse_args()
    reports = [analyze(path) for path in sorted(args.directory.glob("*.svg"))]
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
