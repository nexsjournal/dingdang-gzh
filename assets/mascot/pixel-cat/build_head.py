#!/usr/bin/env python3
"""由同一只像素猫制作透明底、微笑摇头的正方形 SVG 和序列帧。"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from build import make_layers, paths

ROOT = Path(__file__).resolve().parent
SIZE = 84
SCALE = 2
ANGLES = (8, 3, -3, -8)
ORDER = (0, 1, 2, 3, 2, 1)


def make_head() -> Image.Image:
    body, _ = make_layers()
    head = body.crop((0, 0, SIZE, SIZE))
    # 沿两颊和下巴切出头部，去掉羽绒服及其深蓝边缘。
    limits = {59: (19, 74), 60: (20, 73), 61: (22, 71), 62: (25, 69),
              63: (28, 66), 64: (32, 63), 65: (35, 60), 66: (38, 57),
              67: (41, 54), 68: (44, 51), 69: (46, 49)}
    for y in range(59, SIZE):
        left, right = limits.get(y, (SIZE, -1))
        for x in range(SIZE):
            r, g, b, a = head.getpixel((x, y))
            if x < left or x > right or (b > r * 1.2 and b > g * 1.1 and b > 75):
                head.putpixel((x, y), (0, 0, 0, 0))

    draw = ImageDraw.Draw(head)
    fur, ink, iris = (47, 39, 43, 255), (15, 12, 18, 255), (224, 214, 126, 255)
    # 睁开原本半眯的眼睛，保留橙色脸部花纹与黄绿色虹膜。
    for x in (31, 51):
        draw.rectangle((x - 1, 45, x + 11, 53), fill=fur)
        draw.rectangle((x + 1, 45, x + 9, 53), fill=ink)
        draw.rectangle((x, 46, x + 10, 52), fill=ink)
        draw.rectangle((x + 2, 46, x + 8, 52), fill=iris)
        draw.rectangle((x + 1, 47, x + 9, 51), fill=iris)
        draw.rectangle((x + 4, 47, x + 7, 51), fill=ink)
        draw.rectangle((x + 5, 47, x + 6, 48), fill=(255, 255, 247, 255))
    # 重画小鼻头和双弧嘴角，让表情微笑而不改变脸型。
    draw.rectangle((43, 58, 52, 62), fill=(254, 248, 227, 255))
    draw.rectangle((45, 54, 49, 54), fill=(242, 142, 123, 255))
    draw.rectangle((46, 55, 48, 55), fill=(224, 104, 92, 255))
    mouth = (35, 22, 26, 255)
    draw.rectangle((47, 56, 47, 58), fill=mouth)
    for point in ((42, 59), (43, 60), (44, 61), (45, 61), (46, 60), (47, 59),
                  (48, 60), (49, 61), (50, 61), (51, 60), (52, 59)):
        draw.point(point, fill=mouth)

    bounds = head.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("像素猫头部为空")
    head = head.crop(bounds)
    canvas = Image.new("RGBA", (SIZE, SIZE))
    canvas.alpha_composite(head, ((SIZE - head.width) // 2, (SIZE - head.height) // 2))
    return canvas


def poses() -> list[Image.Image]:
    head = make_head()
    # 绕下巴附近倾斜，使用最近邻采样保持方形像素。
    return [head.rotate(angle, resample=Image.Resampling.NEAREST, center=(42, 66),
                        fillcolor=(0, 0, 0, 0)) for angle in ANGLES]


def write_svg(frames: list[Image.Image]) -> None:
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 84 84" shape-rendering="crispEdges" role="img" aria-label="戴橙帽的微笑像素三花猫轻轻摇头">',
        '  <title>微笑摇头的像素猫</title>',
        '  <desc>四个不同的头部姿态按 1、2、3、4、3、2 往返循环。</desc>',
        '  <!-- 复制 data-pixel-cat-head 图组即可嵌入另一张 SVG。 -->',
        '  <g data-pixel-cat-head="true" shape-rendering="crispEdges">',
    ]
    for i, frame in enumerate(frames):
        values = ["1" if item == i else "0" for item in ORDER]
        values.append(values[0])
        parts.extend([
            f'    <g data-head-frame="{i + 1}" opacity="{"1" if i == 0 else "0"}">',
            f'      <animate attributeName="opacity" values="{";".join(values)}" keyTimes="0;0.16666667;0.33333333;0.5;0.66666667;0.83333333;1" calcMode="discrete" dur="2.4s" repeatCount="indefinite"/>',
            paths(frame, "      "),
            '    </g>',
        ])
    parts.extend(['  </g>', '</svg>', ''])
    (ROOT / "pixel-cat-smile-head.svg").write_text("\n".join(parts), encoding="utf-8")


def write_images(frames: list[Image.Image]) -> None:
    frame_dir = ROOT / "head-frames"
    frame_dir.mkdir(exist_ok=True)
    images = [frame.resize((SIZE * SCALE, SIZE * SCALE), Image.Resampling.NEAREST) for frame in frames]
    sheet = Image.new("RGBA", (SIZE * SCALE * len(images), SIZE * SCALE))
    for i, image in enumerate(images):
        image.save(frame_dir / f"frame-{i + 1:02}.png")
        sheet.alpha_composite(image, (i * SIZE * SCALE, 0))
    sheet.save(ROOT / "pixel-cat-smile-head-sprites.png")

    # 共用调色板，0 是透明色；清空上一帧以避免摇头残影。
    colors = sorted({color[:3] for frame in images for _, color in frame.getcolors(256) if color[3]})
    if len(colors) > 255:
        raise ValueError("GIF 调色板超过 255 色")
    color_index = {color: i + 1 for i, color in enumerate(colors)}
    palette = [0, 0, 0] + [channel for color in colors for channel in color]
    palette += [0] * (768 - len(palette))
    gif_frames = []
    for frame in images:
        result = Image.new("P", frame.size)
        result.putpalette(palette)
        raw = frame.tobytes()
        result.putdata([color_index[tuple(raw[i:i + 3])] if raw[i + 3] else 0
                        for i in range(0, len(raw), 4)])
        result.info["transparency"] = 0
        gif_frames.append(result)
    sequence = [gif_frames[i] for i in ORDER]
    sequence[0].save(ROOT / "pixel-cat-smile-head.gif", save_all=True, append_images=sequence[1:],
                     duration=400, loop=0, transparency=0, background=0, disposal=2, optimize=False)


def main() -> None:
    frames = poses()
    write_svg(frames)
    write_images(frames)
    print(f"已生成微笑摇头 SVG、GIF、四帧 PNG 和序列帧图：{ROOT}")


if __name__ == "__main__":
    main()
