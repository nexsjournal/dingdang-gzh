from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


DURATION = '4.4s'
EASE_IN_OUT = '0.45 0 0.55 1'
EASE_OUT = '0.23 1 0.32 1'
LINEAR = '0 0 1 1'
BASE_SCENE_SIZE = 16.0
TEXT_SIZE = 17.0
TEXT_STEP = 17.0
TEXT_BASELINE = 17.0
BOX_HEIGHT = 23.4
VERTICAL_ALIGN = -6.1
SCENE_SCALE = TEXT_SIZE / BASE_SCENE_SIZE


@lru_cache(maxsize=1)
def get_font():
    conventional = Path('/System/Library/Fonts/PingFang.ttc')
    font_paths = [conventional] if conventional.exists() else sorted(
        Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc')
    )
    if not font_paths:
        raise FileNotFoundError('生成字形路径需要 macOS 的 PingFang.ttc（苹方）。')
    return TTFont(font_paths[0], fontNumber=3)


def number(value, precision=4):
    rounded = round(value, precision)
    return f'{rounded:.{precision}f}'.rstrip('0').rstrip('.') if rounded else '0'


def width_for_text(text):
    # 17px 字形可压到盒边，左右由 1px margin 提供呼吸位。
    return {2: 33, 3: 49, 4: 64}[len(text)]


def text_to_paths(text, width):
    font = get_font()
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = TEXT_SIZE / font['head'].unitsPerEm
    left = (width - ((len(text) - 1) * TEXT_STEP + TEXT_SIZE)) / 2
    paths = []
    for index, char in enumerate(text):
        pen = SVGPathPen(glyphs, ntos=lambda value: number(value, 1))
        glyphs[cmap[ord(char)]].draw(
            TransformPen(pen, (scale, 0, 0, -scale, left + index * TEXT_STEP, TEXT_BASELINE))
        )
        paths.append(f'<path d="{pen.getCommands()}" fill="currentColor"/>')
    return ''.join(paths)


def animation(tag, name, values, times, splines, extra=''):
    if len(values) != len(times) or times[0] != 0 or times[-1] != 1 or any(
        left >= right for left, right in zip(times, times[1:])
    ):
        raise ValueError(f'{name}: invalid keyframes')
    attrs = ''
    if splines is not None:
        if len(splines) != len(times) - 1:
            raise ValueError(f'{name}: invalid keySplines')
        attrs = f' calcMode="spline" keySplines="{";".join(splines)}"'
    return (f'<{tag} attributeName="{name}"{extra} values="{";".join(values)}" '
            f'keyTimes="{";".join(number(time) for time in times)}"{attrs} '
            f'dur="{DURATION}" repeatCount="indefinite"/>')


def anim(name, values, times, splines=None):
    return animation('animate', name, values, times, splines)


def anim_tf(kind, values, times, splines=None):
    return animation('animateTransform', 'transform', values, times, splines, f' type="{kind}"')


def wrap_text_morph(text):
    width = width_for_text(text)
    center = number(width / 2)
    center_y = number(BOX_HEIGHT / 2, 2)
    fade = anim('opacity', ['1', '1', '0', '0', '1', '1'],
                [0, .07, .12, .87, .92, 1], [EASE_IN_OUT] * 5)
    scale = anim_tf('scale', ['1', '1', '.5', '.5', '1.06', '1', '1'],
                    [0, .07, .12, .87, .92, .95, 1], [EASE_IN_OUT] * 3 + [EASE_OUT] * 2 + [EASE_IN_OUT])
    return (f'<g>{fade}<g transform="translate({center} {center_y})"><g>{scale}'
            f'<g transform="translate(-{center} -{center_y})">{text_to_paths(text, width)}</g></g></g></g>')


def wrap_scene(inner):
    return f'<g transform="scale({number(SCENE_SCALE)})">{inner}</g>'


def wrap_svg(word, inner):
    width = width_for_text(word)
    height = number(BOX_HEIGHT, 1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" '
            f'data-inline-depth="2.5d" '
            f'style="display:inline-block;vertical-align:{number(VERTICAL_ALIGN, 1)}px;'
            f'overflow:visible;transform:scale(1);margin:0 1px;" '
            f'role="img" aria-label="{word}">{inner}</svg>')


def fade_group(inner, start, enter, leave, end, peak='1'):
    fade = anim('opacity', ['0', '0', peak, peak, '0', '0'],
                [0, start, enter, leave, end, 1], [EASE_IN_OUT] * 5)
    return f'<g opacity="0">{fade}{inner}</g>'


def motion(kind, inner, frames, *, origin=None, linear=False):
    times, values = zip(*frames)
    ease = LINEAR if linear else EASE_IN_OUT
    layer = f'<g>{anim_tf(kind, values, times, [ease] * (len(times) - 1))}{inner}</g>'
    if origin is not None:
        center_x, center_y = origin
        return f'<g transform="translate({center_x} {center_y})">{layer}</g>'
    return layer


def rise(inner, start, peak, settle, distance=4):
    return motion('translate', inner, [
        (0, f'0 {distance}'), (start, f'0 {distance}'), (peak, '0 -.6'),
        (settle, '0 0'), (1, '0 0'),
    ])


def flash(inner, start, peak, end, opacity='1'):
    return f'<g opacity="0">{anim("opacity", ["0", "0", opacity, "0", "0"], [0, start, peak, end, 1], [EASE_IN_OUT] * 4)}{inner}</g>'


def shadow(center_x, radius, center_y=20):
    return f'<ellipse cx="{center_x}" cy="{center_y}" rx="{radius}" ry="1.2" fill="#111827" opacity=".12"/>'


def sparkle(center_x, center_y, color='#FBBF24'):
    return f'<path transform="translate({center_x} {center_y})" d="M0-2.1 .47-.48 2 0 .47.48 0 2.1-.47.48-2 0-.47-.48Z" fill="{color}"/>'
