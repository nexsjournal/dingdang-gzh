#!/usr/bin/env python3
"""生成纯矢量、可导出 GIF 的公众号过程动画 SVG。"""

from __future__ import annotations

import argparse
import unicodedata
from html import escape
from pathlib import Path

from process_storyboards import (
    DURATION,
    DOMAIN_DESCRIPTIONS as STORYBOARD_DESCRIPTIONS,
    SCENE_BUILDERS as STORYBOARD_SCENES,
    build_scene,
    domain_label,
    infer_domain as infer_storyboard_domain,
)

DOMAIN_CHOICES = (
    "auto",
    "documents",
    "engineering",
    "migration",
    "bank",
    "api",
    "chat",
    "rag",
    "agent",
    "development",
    "deployment",
    "automation",
    "design",
)


def font_size(label: str, available: int = 130, maximum: int = 30, minimum: int = 18) -> int:
    units = sum(1 if unicodedata.east_asian_width(char) in "WF" else 0.58 for char in label)
    return min(maximum, max(minimum, int(available / max(units, 1))))


def frame_rect(height: int) -> str:
    """整张过程图只保留这一层清晰、克制的范围边框。"""
    return (
        f'<rect x="1" y="1" width="998" height="{height - 2}" rx="24" '
        'fill="#FFFFFF" stroke="#DCE6EF" stroke-width="2"/>'
    )


def progress_marker() -> str:
    """金色闪电标记当前位置；进度线仍使用主题蓝。"""
    return (
        '<g data-process-pointer="true">'
        '<path d="M-1-15 14-15 6-3 14-3-13 16-5 2-14 2Z" fill="#FFC438" '
        'stroke="#A65A09" stroke-width="1.7" stroke-linejoin="round">'
        '<animateTransform attributeName="transform" type="scale" '
        'values="1;1.12;1;1.04;1" keyTimes="0;.18;.42;.68;1" '
        'calcMode="spline" keySplines="0.45 0 0.55 1;0.23 1 0.32 1;'
        '0.45 0 0.55 1;0.45 0 0.55 1" dur="2.8s" repeatCount="indefinite"/>'
        '</path>'
        '</g>'
    )


def timeline_values(positions: list[tuple[int, int]]) -> tuple[list[str], list[str], list[str]]:
    """生成沿节点移动且每段都有停留的 spline 时间轴。"""
    count = len(positions)
    if count == 1:
        return ["0 0", "0 0"], ["0", "1"], ["0.45 0 0.55 1"]
    first_x, first_y = positions[0]
    target_times = [0.18 + index * (0.64 / (count - 1)) for index in range(count)]
    times = [0, 0.08, *target_times, 1]
    values = ["0 0", "0 0"]
    values.extend(f"{x - first_x} {y - first_y}" for x, y in positions)
    values.append(values[-1])
    splines = ["0.45 0 0.55 1", "0.45 0 0.55 1"]
    splines.extend("0.23 1 0.32 1" for _ in range(count - 1))
    splines.append("0.45 0 0.55 1")
    return values, [f"{value:.5f}".rstrip("0").rstrip(".") for value in times], splines


def active_opacity(index: int, count: int) -> str:
    if index == 0:
        return (
            '<animate attributeName="opacity" values="1;1;0;0" '
            f'keyTimes="0;.94;.98;1" dur="{DURATION}s" repeatCount="indefinite"/>'
        )
    start = 0.18 + index * (0.64 / max(count - 1, 1))
    before = max(0, start - 0.015)
    return (
        '<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;{before:.5f};{start:.5f};.94;.98;1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
    )


def completed_opacity(index: int, count: int) -> str:
    if index == 0:
        return (
            '<animate attributeName="opacity" values="1;1;0;0" '
            f'keyTimes="0;.94;.98;1" dur="{DURATION}s" repeatCount="indefinite"/>'
        )
    start = 0.18 + index * (0.64 / max(count - 1, 1))
    return (
        '<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;{max(0, start - 0.015):.5f};{start:.5f};.94;.98;1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
    )


def node_group(index: int, count: int, x: int, y: int, label: str, width: int = 166) -> str:
    """横向步骤签：左侧大编号，右侧阶段名，禁止文字互相覆盖。"""
    height = 72
    label_available = width - 76
    label_size = font_size(label, label_available, maximum=28, minimum=18)
    left = -width / 2
    top = -height / 2
    start = 0 if index == 0 else 0.18 + index * (0.64 / max(count - 1, 1))
    lift_times = f"0;{max(0, start - 0.015):.5f};{start:.5f};{min(1, start + 0.1):.5f};.94;1"
    number = f"{index + 1:02d}"
    return (
        f'<g transform="translate({x} {y})">'
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 0;0 -5;0 -5;0 0;0 0" '
        f'keyTimes="{lift_times}" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.23 1 0.32 1;'
        '0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
        f'<rect x="{left + 3}" y="{top + 4}" width="{width}" height="{height}" '
        'rx="16" fill="#DCE9F5" opacity=".55"/>'
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" '
        'rx="16" fill="#FFFFFF" stroke="#C4CFDA" stroke-width="2"/>'
        f'<g opacity="0">{completed_opacity(index, count)}'
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="16" '
        'fill="#F4F8FF" stroke="#AFCFFF" stroke-width="2"/></g>'
        f'<rect x="{left + 8}" y="-18" width="44" height="36" rx="10" fill="#EEF2F6"/>'
        f'<text x="{left + 30}" y="8" text-anchor="middle" font-size="24" '
        f'font-weight="800" fill="#59677A">{number}</text>'
        f'<g opacity="0">{active_opacity(index, count)}'
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="16" '
        'fill="#EAF2FF" stroke="#136CFC" stroke-width="3"/>'
        f'<rect x="{left + 8}" y="-18" width="44" height="36" rx="10" fill="#136CFC"/>'
        f'<text x="{left + 30}" y="8" text-anchor="middle" font-size="24" '
        f'font-weight="800" fill="#FFFFFF">{number}</text></g>'
        f'<text x="{left + 63}" y="9" font-size="{label_size}" '
        f'font-weight="750" fill="#152641">{escape(label)}</text>'
        '</g></g>'
    )


def route_path(points: list[tuple[int, int]]) -> str:
    return "M" + " L".join(f"{x} {y}" for x, y in points)


def marker_animation(
    points: list[tuple[int, int]],
    y_offset: int = -72,
    x_offset: int = 0,
) -> tuple[str, str]:
    shifted = [(x + x_offset, y + y_offset) for x, y in points]
    values, times, splines = timeline_values(shifted)
    return (
        f'values="{";".join(values)}" keyTimes="{";".join(times)}" '
        f'calcMode="spline" keySplines="{";".join(splines)}" '
        f'dur="{DURATION}s" repeatCount="indefinite"',
        f"translate({shifted[0][0]} {shifted[0][1]})",
    )


def build_journey(labels: list[str]) -> str:
    count = len(labels)
    left, right = 132, 868
    xs = [left + index * ((right - left) / (count - 1)) for index in range(count)]
    ys = [225 if index % 2 == 0 else 133 for index in range(count)]
    points = [(round(x), y) for x, y in zip(xs, ys)]
    spacing = (right - left) / max(count - 1, 1)
    width = min(176, max(132, round(spacing * 0.84)))
    marker_attrs, marker_transform = marker_animation(points)
    nodes = "".join(
        node_group(index, count, x, y, label, width)
        for index, ((x, y), label) in enumerate(zip(points, labels))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="360" '
        f'viewBox="0 0 1000 360" role="img" '
        f'aria-label="{"，".join(escape(label) for label in labels)} 的流程动画" '
        'data-process-motion="journey" data-process-domain="generic" '
        'style="display:block;width:100%;height:auto;">'
        '<title>过程路径</title><desc>金色闪电沿连续路径逐站推进，蓝线记录进度。</desc>'
        f'{frame_rect(360)}'
        f'<path d="{route_path(points)}" fill="none" stroke="#D1D9E3" stroke-width="5" '
        'stroke-linecap="round" stroke-dasharray="5 10"/>'
        f'<path d="{route_path(points)}" pathLength="100" fill="none" stroke="#136CFC" '
        'stroke-width="6" stroke-linecap="round" stroke-dasharray="100" stroke-dashoffset="100">'
        '<animate attributeName="stroke-dashoffset" values="100;100;0;0" '
        'keyTimes="0;.12;.84;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
        '</path>'
        f'{nodes}'
        f'<g transform="{marker_transform}"><g><animateTransform attributeName="transform" '
        f'type="translate" {marker_attrs}/>{progress_marker()}</g></g>'
        f'<g transform="translate({points[-1][0] + 55} {points[-1][1] + 54})" opacity="0">'
        '<animate attributeName="opacity" values="0;0;1;1;0;0" '
        'keyTimes="0;.82;.86;.94;.98;1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
        '<circle r="15" fill="#C3F84A" stroke="#152641" stroke-width="2"/>'
        '<path d="M-7 0l5 5 10-11" fill="none" stroke="#152641" stroke-width="2.5" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '</g></svg>'
    )


def build_track(labels: list[str]) -> str:
    count = len(labels)
    left, right = 130, 870
    xs = [left + index * ((right - left) / (count - 1)) for index in range(count)]
    points = [(round(x), 148) for x in xs]
    spacing = (right - left) / max(count - 1, 1)
    width = min(176, max(132, round(spacing * 0.84)))
    marker_attrs, marker_transform = marker_animation(points, y_offset=54)
    nodes = "".join(
        node_group(index, count, x, y, label, width)
        for index, ((x, y), label) in enumerate(zip(points, labels))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="255" '
        f'viewBox="0 0 1000 255" role="img" '
        f'aria-label="{"，".join(escape(label) for label in labels)} 的线性流程动画" '
        'data-process-motion="track" data-process-domain="generic" '
        'style="display:block;width:100%;height:auto;">'
        '<title>线性流程</title><desc>蓝色进度线沿水平轨道延伸，金色闪电逐站推进。</desc>'
        f'{frame_rect(255)}'
        f'<path d="M{left} 148H{right}" stroke="#D1D9E3" stroke-width="7" stroke-linecap="round"/>'
        + "".join(
            f'<path d="M{x} 184V190" stroke="#AFCFFF" stroke-width="2.5" '
            'stroke-linecap="round" opacity=".55"/>'
            for x, _ in points
        )
        +
        f'<path d="M{left} 148H{right}" pathLength="100" stroke="#136CFC" stroke-width="7" '
        'stroke-linecap="round" stroke-dasharray="100" stroke-dashoffset="100">'
        '<animate attributeName="stroke-dashoffset" values="100;100;0;0" '
        'keyTimes="0;.12;.84;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1" '
        f'dur="{DURATION}s" repeatCount="indefinite"/>'
        '</path>'
        f'{nodes}'
        f'<g transform="{marker_transform}"><g><animateTransform attributeName="transform" '
        f'type="translate" {marker_attrs}/>{progress_marker()}</g></g>'
        '</svg>'
    )


def storyboard_headers(labels: list[str]) -> str:
    headers: list[str] = []
    for index, (x, label) in enumerate(zip((70, 365, 660), labels)):
        start = (0.045, 0.265, 0.59)[index]
        label_size = font_size(label, 215, maximum=30, minimum=16)
        headers.append(
            f'<text x="{x}" y="56" font-size="23" font-family="ui-monospace,Menlo,monospace" '
            f'font-weight="700" fill="#136CFC">{index + 1:02d}</text>'
            f'<text x="{x + 46}" y="57" font-size="{label_size}" '
            f'font-weight="700" fill="#152641">{escape(label)}</text>'
            f'<path d="M{x} 76h270" stroke="#DCE6EF" stroke-width="2"/>'
            f'<rect x="{x}" y="74" width="0" height="4" rx="2" fill="#136CFC">'
            f'<animate attributeName="width" values="0;0;270;270;0" '
            f'keyTimes="0;{start:.3f};{start + 0.11:.3f};.94;1" '
            f'dur="{DURATION}s" repeatCount="indefinite"/></rect>'
        )
    return "".join(headers)


DOMAIN_SCENES = STORYBOARD_SCENES
DOMAIN_DESCRIPTIONS = STORYBOARD_DESCRIPTIONS


def infer_domain(labels: list[str]) -> str | None:
    return infer_storyboard_domain(labels)


def build_storyboard(labels: list[str], domain: str = "auto") -> str:
    if len(labels) != 3:
        raise ValueError("storyboard 模式需要恰好 3 个标签")
    resolved_domain = infer_domain(labels) if domain == "auto" else domain
    if resolved_domain is None:
        raise ValueError("无法从阶段词可靠推断 storyboard 领域；请显式传入 --domain，或改用 journey/track")
    if resolved_domain not in DOMAIN_SCENES:
        raise ValueError(f"未知 storyboard 领域：{resolved_domain}")
    scene = "".join(
        f'<g data-storyboard-act="{index + 1}" transform="translate({column} 91)">'
        f'{build_scene(resolved_domain, index)}</g>'
        for index, column in enumerate((70, 365, 660))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="340" '
        'viewBox="0 0 1000 340" role="img" '
        f'aria-label="{"，".join(escape(label) for label in labels)} 的三幕过程动画" '
        f'data-process-motion="storyboard" data-process-domain="{resolved_domain}" '
        f'data-process-template="benchmark" data-process-benchmark-source="{resolved_domain}" '
        'font-family="-apple-system,BlinkMacSystemFont,PingFang SC,Microsoft YaHei,sans-serif" '
        'style="display:block;width:100%;height:auto;letter-spacing:0;">'
        f'<title>三幕过程：{domain_label(resolved_domain)}</title>'
        f'<desc>{DOMAIN_DESCRIPTIONS[resolved_domain]}</desc>'
        f'{frame_rect(340)}{storyboard_headers(labels)}'
        '<path d="m349 196 7 7-7 7m295-14 7 7-7 7" fill="none" '
        'stroke="#ABC2DD" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        f'{scene}</svg>'
    )


def build_svg(labels: list[str], mode: str, domain: str = "auto") -> str:
    if mode == "journey":
        return build_journey(labels)
    if mode == "track":
        return build_track(labels)
    return build_storyboard(labels, domain)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", nargs="+", required=True, metavar="阶段")
    parser.add_argument("--mode", choices=("journey", "track", "storyboard"), default="journey")
    parser.add_argument(
        "--domain",
        choices=DOMAIN_CHOICES,
        default="auto",
        help="storyboard 的语义领域；auto 会根据阶段词推断",
    )
    parser.add_argument("-o", "--out", required=True, type=Path)
    args = parser.parse_args()
    if not 3 <= len(args.labels) <= 6:
        parser.error("需要 3–6 个阶段标签")
    if args.mode == "storyboard" and len(args.labels) != 3:
        parser.error("storyboard 模式需要恰好 3 个阶段标签")
    if any(not label.strip() or len(label) > 12 for label in args.labels):
        parser.error("每个阶段标签需为 1–12 个字符")
    if args.out.exists():
        parser.error(f"输出已存在，避免覆盖：{args.out}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    source = build_svg(args.labels, args.mode, args.domain)
    args.out.write_text(source, encoding="utf-8")
    resolved_domain = (
        infer_domain(args.labels)
        if args.mode == "storyboard" and args.domain == "auto"
        else args.domain
    )
    domain_note = f"，领域 {resolved_domain}" if args.mode == "storyboard" else ""
    print(f"已生成 SVG：{args.out}；模式 {args.mode}{domain_note}，循环时长 {DURATION:g} 秒。")
    if args.mode == "storyboard":
        print("提示：该文件是基准样片，最终文章必须按正文对象重绘并移除 data-process-template=\"benchmark\"。")


if __name__ == "__main__":
    main()
