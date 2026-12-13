#!/usr/bin/env python3
"""由双猫矢量源生成 800×128 公众号顶部动态横幅。"""

from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parent.parent
CATS = ROOT / 'assets/mascot/two-cats-header.svg'
DEFAULT_OUT = ROOT / 'assets/article-header.svg'
BLUE = '#136CFC'
INK = '#152641'


def number(value: float) -> str:
    value = round(value, 2)
    return str(int(value)) if value == int(value) else f'{value:.2f}'.rstrip('0').rstrip('.')


def default_font() -> Path:
    candidates = [Path('/System/Library/Fonts/PingFang.ttc')]
    candidates.extend(sorted(Path('/System/Library/AssetsV2').glob(
        'com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc'
    )))
    return next((path for path in candidates if path.is_file()), candidates[0])


def font_index(font_path: Path) -> int:
    if font_path.suffix.lower() not in {'.ttc', '.otc'}:
        return 0
    collection = TTCollection(str(font_path), lazy=True)
    try:
        names = [font['name'].getDebugName(6) or '' for font in collection.fonts]
        for preferred in ('PingFangSC-Semibold', 'SourceHanSansSC-Semibold', 'SourceHanSansSC-Bold'):
            if preferred in names:
                return names.index(preferred)
        if font_path.name.lower() == 'pingfang.ttc':
            raise ValueError('苹方字体集中未找到简体中粗体')
        return 0
    finally:
        collection.close()


class Outliner:
    def __init__(self, font_path: Path, index: int | None = None) -> None:
        self.font = TTFont(str(font_path), fontNumber=font_index(font_path) if index is None else index)
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()
        self.units = self.font['head'].unitsPerEm

    def text(self, content: str, x: float, baseline: float, size: float, fill: str,
             spacing: float = 0) -> tuple[str, float]:
        scale = size / self.units
        pen = SVGPathPen(self.glyphs, ntos=number)
        cursor = x
        for char in content:
            name = self.cmap.get(ord(char))
            if name is None:
                raise ValueError(f'字体缺少字符：{char!r}')
            self.glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, baseline)))
            cursor += self.font['hmtx'][name][0] * scale + spacing
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>', cursor


def cats_group() -> str:
    source = CATS.read_text(encoding='utf-8')
    start = source.index('<svg')
    start = source.index('>', start) + 1
    end = source.rindex('</svg>')
    shapes = source[start:end].strip()
    return (f'<g data-header-cats="true" transform="translate(22 4) scale(0.5)">\n'
            f'    {shapes}\n  </g>')


def chip() -> str:
    return '''<g fill="none" stroke="#136CFC" stroke-width="2.2" stroke-linecap="round">
      <path d="M10 4v5 M19 4v5 M28 4v5 M37 4v5 M10 35v5 M19 35v5 M28 35v5 M37 35v5 M3 12h5 M3 21h5 M3 30h5 M39 12h5 M39 21h5 M39 30h5"/>
      <rect x="8" y="8" width="31" height="28" rx="4" fill="#136CFC"/>
      <rect x="15" y="14" width="17" height="16" rx="2" fill="#FFFFFF" stroke="none"/>
      <path d="M19 22h9 M23.5 18v8" stroke="#F75C03"/>
    </g>'''


def model() -> str:
    return '''<g fill="none" stroke="#136CFC" stroke-width="2.1" stroke-linecap="round">
      <path d="M9 10 22 5 37 12 35 30 22 38 8 31Z M9 10 22 20 37 12 M8 31 22 20 35 30 M22 5v15m0 0v18"/>
      <circle cx="9" cy="10" r="3.2" fill="#136CFC"/><circle cx="22" cy="5" r="3.2" fill="#C3F84A"/>
      <circle cx="37" cy="12" r="3.2" fill="#136CFC"/><circle cx="8" cy="31" r="3.2" fill="#136CFC"/>
      <circle cx="35" cy="30" r="3.2" fill="#136CFC"/><circle cx="22" cy="38" r="3.2" fill="#136CFC"/>
      <circle cx="22" cy="20" r="4.5" fill="#F75C03" stroke="#FFFFFF"/>
    </g>'''


def skill() -> str:
    return '''<g stroke-linecap="round" stroke-linejoin="round">
      <rect x="7" y="5" width="31" height="34" rx="5" fill="#136CFC"/>
      <path d="M15 15h15 M15 21h9 M15 27h11" stroke="#FFFFFF" stroke-width="2.4"/>
      <path d="M34 24l2 5 5 2-5 2-2 5-2-5-5-2 5-2Z" fill="#C3F84A" stroke="#136CFC" stroke-width="1.2"/>
      <circle cx="33" cy="11" r="3" fill="#F75C03"/>
    </g>'''


def computer() -> str:
    return '''<g fill="none" stroke="#136CFC" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="6" width="40" height="27" rx="4" fill="#FFFFFF"/>
      <path d="M4 27h38 M23 33v6 M15 40h16"/>
      <path d="m14 15-4 3 4 3 M24 15l4 3-4 3" stroke="#F75C03"/>
      <path d="m21 13-3 10"/>
    </g>'''


def mobile() -> str:
    return '''<g fill="none" stroke="#136CFC" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <rect x="11" y="2" width="24" height="40" rx="5" fill="#FFFFFF"/>
      <path d="M19 7h8 M20 36h6"/>
      <path d="M16 17h14v10H16z" fill="#DDEEFF" stroke="none"/>
      <path d="m18 23 3-3 2 2 3-4 3 5" stroke="#F75C03" stroke-width="2"/>
    </g>'''


def agent() -> str:
    return '''<g fill="none" stroke="#136CFC" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <path d="M23 4v6 M19 4h8 M7 19H4v9h3 M39 19h3v9h-3"/>
      <circle cx="23" cy="4" r="2.5" fill="#F75C03" stroke="none"/>
      <rect x="7" y="10" width="32" height="28" rx="6" fill="#FFFFFF"/>
      <circle cx="17" cy="22" r="3" fill="#136CFC" stroke="none"/>
      <circle cx="29" cy="22" r="3" fill="#136CFC" stroke="none"/>
      <path d="M17 30h12"/>
    </g>'''


def times(*seconds: float) -> str:
    """将秒数转换为 9.6 秒循环所需的 SMIL keyTimes。"""
    return ';'.join(f'{second / 9.6:.5f}'.rstrip('0').rstrip('.') for second in seconds)


def build(font_path: Path, index: int | None = None) -> str:
    font = Outliner(font_path, index)
    heading = []
    title = '你的AI学习搭子'
    # 字号略小、字间留白更宽；AI 保持为一个视觉单词。
    size, baseline = 64, 88
    gaps = [2.5 if title[i:i + 2] == 'AI' else 9 for i in range(len(title) - 1)]
    advance = sum(font.font['hmtx'][font.cmap[ord(char)]][0] * size / font.units for char in title) + sum(gaps)
    x = 440 - advance / 2
    for i, char in enumerate(title):
        gap = gaps[i] if i < len(gaps) else 0
        path, x = font.text(char, x, baseline, size, BLUE if char in 'AI' else INK, spacing=gap)
        appear = .12 + i * .19
        vanish = 3.6 + (len(title) - 1 - i) * .10
        heading.append(f'''<g data-title-glyph="{i + 1}" opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{times(0, appear, appear + .08, vanish, vanish + .3, 9.6)}" dur="9.6s" repeatCount="indefinite"/>
      {path}
    </g>''')

    icons = [
        ('大模型', model()),
        ('芯片', chip()),
        ('Skill', skill()),
        ('电脑', computer()),
        ('手机', mobile()),
        ('智能体', agent()),
    ]
    icon_paths = []
    for i, (label, icon) in enumerate(icons):
        # 标题从右向左消失，图标也按同方向出现，减少与尚未退场的文字重叠。
        appear = 3.68 + (len(icons) - 1 - i) * .15
        vanish = 8.25 + i * .12
        icon_paths.append(f'''<g data-icon="{label}" opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{times(0, appear, appear + .3, vanish, vanish + .4, 9.6)}" dur="9.6s" repeatCount="indefinite"/>
      <g transform="translate({141 + i * 110} 35) scale(1.3)">{icon}</g>
    </g>''')
    titlepaths = '\n    '.join(heading)
    iconpaths = '\n    '.join(icon_paths)
    cats = cats_group()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="128" viewBox="0 0 800 128" role="img" aria-label="你的AI学习搭子：两只围围巾的三花猫，标题逐字出现并与大模型、芯片、技能、电脑、手机和智能体图标交替">
  <title>你的AI学习搭子</title>
  <desc>两只围围巾的三花猫在左侧；右侧黑体标题逐字出现，停留后切换为六个图标，再淡出并循环。</desc>
  <rect width="800" height="128" fill="#F7FBFF"/>
  {cats}
  <g aria-label="你的AI学习搭子">
    {titlepaths}
  </g>
  <g aria-label="大模型、芯片、技能、电脑、手机与智能体图标">
    {iconpaths}
  </g>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', type=Path, default=None, help='支持中英文的字体文件，默认苹方简体中粗体')
    parser.add_argument('--font-index', type=int, default=None, help='字体集合中的字体索引，默认自动选择')
    parser.add_argument('-o', '--out', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--force', action='store_true', help='允许覆盖已有输出')
    args = parser.parse_args()
    if args.out.exists() and not args.force:
        parser.error('输出已存在；如需重新生成，请指定 --force')
    selected_font = args.font or default_font()
    if not selected_font.is_file():
        parser.error('找不到字体；请通过 --font 指定支持中英文的字体文件')
    try:
        result = build(selected_font, args.font_index)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(result, encoding='utf-8')
    print(f'已生成 {args.out}')


if __name__ == '__main__':
    main()
