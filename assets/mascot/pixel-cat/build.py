#!/usr/bin/env python3
"""由角色原图生成透明像素序列帧、自包含 SVG 和预览 GIF。"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
GRID = (108, 144)
CROP = (7, 9, 91, 141)
SCALE = 4
# 尾尖纵向偏移，尾根保持固定；各列位移取整，保留方形像素。
TAIL_SHIFTS = (-8, -3, 3, 8)
ORDER = (0, 1, 2, 3, 2, 1)


def make_layers() -> tuple[Image.Image, list[Image.Image]]:
    original = Image.open(ROOT / "pixel-cat-source.png").convert("RGBA")
    original = original.resize(GRID, Image.Resampling.LANCZOS)
    pixel = original.convert("RGB").quantize(
        colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    ).convert("RGBA")
    pixel.putalpha(original.getchannel("A").point(lambda value: 255 if value >= 128 else 0))

    body = pixel.copy()
    tail = Image.new("RGBA", GRID)
    # 抽出在身体左侧的原始尾巴，身体图层覆盖尾根的接缝。
    for y in range(106, GRID[1]):
        for x in range(37):
            if (y < 116 and x < 29) or y >= 116:
                color = pixel.getpixel((x, y))
                if color[3]:
                    tail.putpixel((x, y), color)
                    body.putpixel((x, y), (0, 0, 0, 0))

    tails = []
    for shift in TAIL_SHIFTS:
        pose = Image.new("RGBA", GRID)
        for y in range(106, GRID[1]):
            for x in range(37):
                color = tail.getpixel((x, y))
                if color[3]:
                    weight = min(1, max(0, (37 - x) / 23))
                    target_y = y + round(shift * weight)
                    if 0 <= target_y < GRID[1]:
                        pose.putpixel((x, target_y), color)
        tails.append(pose.crop(CROP))
    return body.crop(CROP), tails


def paths(image: Image.Image, indent: str) -> str:
    """按颜色合并每行连续像素，输出完全自包含的矢量路径。"""
    groups: dict[tuple[int, int, int], list[str]] = defaultdict(list)
    for y in range(image.height):
        x = 0
        while x < image.width:
            color = image.getpixel((x, y))
            if color[3] == 0:
                x += 1
                continue
            end = x + 1
            while end < image.width and image.getpixel((end, y)) == color:
                end += 1
            width = end - x
            groups[color[:3]].append(f"M{x} {y}h{width}v1h-{width}z")
            x = end
    return "\n".join(
        f'{indent}<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(parts)}"/>'
        for (r, g, b), parts in sorted(groups.items())
    )


def write_svg(body: Image.Image, tails: list[Image.Image]) -> None:
    key_times = "0;0.16666667;0.33333333;0.5;0.66666667;0.83333333;1"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="336" height="528" viewBox="0 0 84 132" shape-rendering="crispEdges" role="img" aria-label="戴橙帽和蓝色羽绒服、摇尾巴的像素三花猫">',
        '  <title>摇尾巴的像素三花猫</title>',
        '  <desc>四个尾巴姿态，按 1、2、3、4、3、2 顺序往返循环。</desc>',
        '  <!-- 尾巴位于身体下方；复制 data-pixel-cat 图组即可嵌入其他 SVG。 -->',
        '  <g data-pixel-cat="true" shape-rendering="crispEdges">',
    ]
    for index, tail in enumerate(tails):
        frame_values = ["1" if frame == index else "0" for frame in ORDER]
        frame_values.append(frame_values[0])
        values = ";".join(frame_values)
        opacity = "1" if index == 0 else "0"
        parts.extend([
            f'    <g data-tail-frame="{index + 1}" opacity="{opacity}">',
            f'      <animate attributeName="opacity" values="{values}" keyTimes="{key_times}" calcMode="discrete" dur="2.4s" repeatCount="indefinite"/>',
            paths(tail, "      "),
            '    </g>',
        ])
    parts.extend(['    <g data-cat-body="true">', paths(body, "      "), '    </g>', '  </g>', '</svg>', ''])
    (ROOT / "pixel-cat-tail.svg").write_text("\n".join(parts), encoding="utf-8")


def write_images(body: Image.Image, tails: list[Image.Image]) -> None:
    frames = []
    frame_dir = ROOT / "frames"
    frame_dir.mkdir(exist_ok=True)
    for index, tail in enumerate(tails, start=1):
        frame = tail.copy()
        frame.alpha_composite(body)
        frame = frame.resize((body.width * SCALE, body.height * SCALE), Image.Resampling.NEAREST)
        frame.save(frame_dir / f"frame-{index:02d}.png")
        frames.append(frame)

    sheet = Image.new("RGBA", (frames[0].width * len(frames), frames[0].height))
    for index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (index * frame.width, 0))
    sheet.save(ROOT / "pixel-cat-tail-sprites.png")

    # 四帧共用调色板，索引 0 保留为透明色，避免 GIF 出现透明残影。
    colors = sorted({color[:3] for frame in frames for _, color in frame.getcolors(256) if color[3]})
    if len(colors) > 255:
        raise ValueError("GIF 调色板超过 255 色")
    indices = {color: index + 1 for index, color in enumerate(colors)}
    palette = [0, 0, 0] + [channel for color in colors for channel in color]
    palette += [0] * (768 - len(palette))
    gif_frames = []
    for frame in frames:
        indexed = Image.new("P", frame.size)
        indexed.putpalette(palette)
        raw = frame.tobytes()
        indexed.putdata([indices[tuple(raw[i:i + 3])] if raw[i + 3] else 0 for i in range(0, len(raw), 4)])
        indexed.info["transparency"] = 0
        gif_frames.append(indexed)
    sequence = [gif_frames[index] for index in ORDER]
    sequence[0].save(
        ROOT / "pixel-cat-tail.gif", save_all=True, append_images=sequence[1:],
        duration=400, loop=0, transparency=0, background=0, disposal=2, optimize=False,
    )


def main() -> None:
    body, tails = make_layers()
    write_svg(body, tails)
    write_images(body, tails)
    print(f"已生成 SVG、GIF、四帧 PNG 和序列帧图：{ROOT}")


if __name__ == "__main__":
    main()
