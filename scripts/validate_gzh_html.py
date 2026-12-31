#!/usr/bin/env python3
"""检查公众号正文的结构、单层边距和图片；不能替代微信草稿预览。"""

from __future__ import annotations

import argparse
import base64
import binascii
import io
import math
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
BAD_TAGS = {"html", "head", "body", "div", "script", "iframe", "table", "thead", "tbody", "tr", "td", "th", "input"}
CJK = re.compile(r"[\u3400-\u9fff]")
WECHAT_IMAGE_HOSTS = ("mmbiz.qpic.cn", "mmbiz.qlogo.cn")
INLINE_CYCLE_SECONDS = 4.4
INLINE_WORD_WIDTHS = {2: 33, 3: 49, 4: 64}
INLINE_WORD_HEIGHT = "23.4"
INLINE_VERTICAL_ALIGN = "-6.1px"
INLINE_SHAPES = {"path", "rect", "circle", "ellipse", "line", "polygon", "polyline"}
INLINE_ANIMATIONS = {"animate", "animatetransform"}
INLINE_ELEMENTS = INLINE_SHAPES | INLINE_ANIMATIONS | {"g", "title", "desc"}
MIN_PROCESS_CYCLE_SECONDS = 5.6
BODY_FONT_SIZE = "17px"
BODY_FONT_WEIGHT = "400"
BODY_LINE_HEIGHT = "2"
BODY_COLOR = "#1c1f26"
BODY_LETTER_SPACING = "0.3px"


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sections: int = 0
    images: int = 0
    svgs: int = 0
    highlights: int = 0
    secondary_highlights: int = 0
    inline_animations: int = 0
    static_inline_svgs: int = 0
    invalid_inline_animations: int = 0
    process_animations: int = 0
    short_process_animations: int = 0
    benchmark_process_animations: int = 0
    body_cjk_chars: int = 0
    required_highlights: int = 0
    required_secondary_highlights: int = 0
    required_inline_animations: int = 0
    required_process_animations: int = 0

    def error(self, message: str) -> None:
        if message not in self.errors:
            self.errors.append(message)

    def warn(self, message: str) -> None:
        if message not in self.warnings:
            self.warnings.append(message)


@dataclass
class SectionContext:
    style: str
    root: bool
    paragraphs: int = 0
    images: int = 0
    svgs: int = 0
    nested_sections: int = 0
    text_length: int = 0


@dataclass
class InlineLayer:
    opacity: str
    fades: list[list[str]] = field(default_factory=list)
    glyphs: int = 0
    shapes: int = 0
    transforms: set[str] = field(default_factory=set)
    local_animations: int = 0

    def has_fade(self, first: str, middle: str) -> bool:
        return any(values[0] == values[-1] == first and middle in values[1:-1] for values in self.fades)


@dataclass
class InlineWord:
    attrs: dict[str, str | None]
    depth: int
    in_paragraph: bool
    layers: list[InlineLayer] = field(default_factory=list)
    animations: int = 0
    timings: set[tuple[float, float, str]] = field(default_factory=set)
    unsupported_markup: bool = False

    @property
    def label(self) -> str:
        return self.attrs.get("aria-label") or self.attrs.get("data-inline-motion") or "未标注词语"

    def add_node(self, tag: str, attrs: dict[str, str | None], depth: int) -> None:
        if tag not in INLINE_ELEMENTS or any(
            key in attrs for key in ("href", "xlink:href", "id")
        ) or any("url(" in (value or "").lower() for value in attrs.values()):
            self.unsupported_markup = True
        relative_depth = depth - self.depth
        if relative_depth == 0:
            if tag == "g":
                self.layers.append(InlineLayer(attrs.get("opacity") or "1"))
            elif tag not in {"title", "desc"}:
                self.unsupported_markup = True
        if self.layers and tag in INLINE_SHAPES and relative_depth > 0:
            self.layers[-1].shapes += 1
            if tag == "path" and attrs.get("fill") == "currentColor" and attrs.get("d"):
                self.layers[-1].glyphs += 1
        if tag not in INLINE_ANIMATIONS:
            return
        self.animations += 1
        begin = attrs.get("begin") or "0s"
        self.timings.add((smil_duration_seconds(attrs.get("dur")), smil_duration_seconds(begin, invalid=-1),
                          attrs.get("repeatcount") or ""))
        if not self.layers:
            return
        if relative_depth > 1:
            self.layers[-1].local_animations += 1
        if tag == "animate" and relative_depth == 1 and attrs.get("attributename") == "opacity":
            self.layers[-1].fades.append([value.strip() for value in (attrs.get("values") or "").split(";")])
        if tag == "animatetransform" and attrs.get("attributename") == "transform" and attrs.get("type"):
            self.layers[-1].transforms.add(attrs["type"])

    def issues(self) -> list[str]:
        issues = []
        width = INLINE_WORD_WIDTHS.get(len(self.label)) if re.fullmatch(r"[\u3400-\u9fff]{2,4}", self.label) else None
        view_box = (self.attrs.get("viewbox") or "").replace(",", " ").split()
        if (not self.in_paragraph or not width or self.attrs.get("role") != "img"
                or self.attrs.get("aria-label") != self.label or self.attrs.get("aria-hidden") == "true"):
            issues.append("须放在正文段落原词位置，使用 role=img 和 2–4 字原词 aria-label")
        if (self.attrs.get("width") != str(width) or self.attrs.get("height") != INLINE_WORD_HEIGHT
                or view_box != ["0", "0", str(width), INLINE_WORD_HEIGHT]):
            issues.append("词盒应为 33/49/64×23.4，viewBox 与宽高一致")
        if self.attrs.get("data-inline-depth") != "2.5d":
            issues.append("插画须按 2.5D 标准绘制，并标注 data-inline-depth=\"2.5d\"")
        style = self.attrs.get("style") or ""
        declarations = {key.strip().lower(): value.strip().lower()
                        for key, _, value in (item.partition(":") for item in style.split(";"))}
        if (declarations.get("display") != "inline-block" or declarations.get("vertical-align") != INLINE_VERTICAL_ALIGN
                or declarations.get("overflow") != "visible" or css_sides(style, "margin") != ("1px", "1px")):
            issues.append("缺少行内词盒样式（inline-block、-6.1px 基线、左右 1px 间距、overflow:visible）")
        if len(self.timings) != 1 or any(
            duration != INLINE_CYCLE_SECONDS or begin < 0 or not math.isfinite(begin) or repeat != "indefinite"
            for duration, begin, repeat in self.timings
        ):
            issues.append("所有轨道须共用 4.4s 循环和同一 begin")
        if self.unsupported_markup:
            issues.append("词位 SVG 须使用自包含纯矢量与 SMIL")
        if len(self.layers) != 2:
            issues.append("需要两个顶层 g，依次承载词字和插画")
        else:
            text, scene = self.layers
            if (text.opacity != "1" or text.glyphs != len(self.label) or text.shapes != text.glyphs
                    or not text.has_fade("1", "0") or "scale" not in text.transforms):
                issues.append("词字组须用 currentColor 字形首尾显示、中段淡出并缩放")
            if scene.opacity != "0" or not scene.shapes or not scene.local_animations or not scene.has_fade("0", "1"):
                issues.append("插画组须从 opacity=0 展开，包含场景内动作并在循环末尾退场")
        return issues


def css_sides(style: str, prop: str) -> tuple[str, str]:
    left = right = "0"
    for item in style.split(";"):
        key, sep, value = item.partition(":")
        if not sep:
            continue
        key, value = key.strip().lower(), value.strip().lower()
        if key == prop:
            values = value.split()
            if len(values) == 1:
                left = right = values[0]
            elif len(values) in (2, 3):
                left = right = values[1]
            elif len(values) == 4:
                right, left = values[1], values[3]
        elif key == prop + "-left":
            left = value
        elif key == prop + "-right":
            right = value
    return left, right


def css_declarations(style: str) -> dict[str, str]:
    declarations: dict[str, str] = {}
    for item in style.split(";"):
        key, separator, value = item.partition(":")
        if separator:
            declarations[key.strip().lower()] = value.strip().lower()
    return declarations


def is_zero(value: str) -> bool:
    return value == "auto" or bool(re.fullmatch(r"[+-]?0+(?:\.0+)?(?:px|em|rem|%|pt)?(?:\s*!important)?", value))


def is_expected_px(value: str, expected: int) -> bool:
    return bool(re.fullmatch(rf"{expected}(?:\.0+)?px(?:\s*!important)?", value)) or (expected == 0 and is_zero(value))


def bounded_px(value: str, limit: int) -> bool:
    if is_zero(value):
        return True
    match = re.fullmatch(r"(\d+(?:\.\d+)?)px", value)
    return bool(match and float(match.group(1)) <= limit)


def editorial_minimums(body_cjk_chars: int) -> tuple[int, int, int]:
    """返回当前档位要求的绿色重点、浅黄次重点和行内动画数。"""
    if body_cjk_chars < 800:
        return 3, 3, 3
    if body_cjk_chars <= 2000:
        return 4, 4, 4
    if body_cjk_chars <= 4000:
        return 6, 6, 5
    return 8, 8, 6


def process_motion_minimum(body_cjk_chars: int) -> int:
    """返回过程型大图建议数量：短 1、中长 2、超长 3。"""
    if body_cjk_chars < 1200:
        return 1
    if body_cjk_chars <= 5000:
        return 2
    return 3


def smil_duration_seconds(value: str | None, invalid: float = 0) -> float:
    """解析常见的 SMIL 秒/毫秒时长；无法解析时返回 0。"""
    if not value:
        return invalid
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?|\.\d+)\s*(ms|s)\s*", value, re.I)
    if not match:
        return invalid
    number = float(match.group(1))
    return number / 1000 if match.group(2).lower() == "ms" else number


def html_attr(attrs: dict[str, str | None], name: str) -> str | None:
    """兼容 HTMLParser 对 SVG 驼峰属性的小写化。"""
    return attrs.get(name) or attrs.get(name.lower())


def is_local_inset(section: SectionContext) -> bool:
    """允许引言、图片框、深色代码块和 IP 卡片内部留白，禁止全文缩进。"""
    style = section.style.lower()
    compact = style.replace(" ", "")
    left, right = css_sides(style, "padding")
    quote = ("border-left:" in style.replace(" ", "") and bounded_px(left, 16)
             and is_zero(right) and section.paragraphs == 1 and section.images == 0
             and section.nested_sections == 0)
    bordered = bool(re.search(r"(?:^|;)\s*border\s*:", style)) and "border-radius" in style
    image_frame = (bordered and bounded_px(left, 6) and bounded_px(right, 6)
                   and section.images + section.svgs == 1 and section.paragraphs == 0
                   and section.nested_sections <= 1 and section.text_length == 0)
    profile = (bordered and re.search(r"display\s*:\s*flex", style)
               and "background" in style and bounded_px(left, 20) and bounded_px(right, 20)
               and section.images == 1 and section.paragraphs == 2
               and section.nested_sections <= 2 and section.text_length <= 200)
    code_header = ("background:#111b2b" in compact and "display:flex" in compact
                   and bounded_px(left, 12) and bounded_px(right, 12)
                   and section.images == 0 and section.paragraphs >= 1
                   and section.nested_sections <= 1)
    code_body = ("background:#0b1220" in compact and bounded_px(left, 14)
                 and bounded_px(right, 14) and section.images == 0
                 and section.paragraphs >= 1 and section.nested_sections == 0)
    return bool(quote or image_frame or profile or code_header or code_body)


def wechat_image_url(value: str) -> bool:
    try:
        url = urlsplit(value)
        host = (url.hostname or "").lower()
        return url.scheme.lower() in {"http", "https"} and any(host == d or host.endswith("." + d) for d in WECHAT_IMAGE_HOSTS)
    except ValueError:
        return False


def verify_data_uri(value: str) -> str | None:
    match = re.fullmatch(r"data:image/(png|jpeg|gif|webp);base64,([a-zA-Z0-9+/=\s]+)", value, re.I)
    if not match:
        return "data URI 不是完整的 PNG、JPEG、GIF 或 WebP base64"
    try:
        raw = base64.b64decode(re.sub(r"\s+", "", match.group(2)), validate=True)
        with Image.open(io.BytesIO(raw)) as image:
            expected = {"jpg": "jpeg"}.get(image.format.lower(), image.format.lower())
            if expected != match.group(1).lower():
                return "data URI 类型与图片内容不一致"
            for frame in range(getattr(image, "n_frames", 1)):
                image.seek(frame)
                image.load()
    except (ValueError, binascii.Error, OSError, AttributeError):
        return "base64 图片无法完整解码"
    return None


class Checker(HTMLParser):
    def __init__(
        self,
        result: Result,
        file_dir: Path,
        stage: str,
        gutter: int,
        require_emphasis: bool,
        require_typography: bool,
    ):
        super().__init__(convert_charrefs=True)
        self.result = result
        self.file_dir = file_dir
        self.stage = stage
        self.gutter = gutter
        self.require_emphasis = require_emphasis
        self.require_typography = require_typography
        self.stack: list[tuple[str, bool]] = []
        self.sections: list[SectionContext] = []
        self.root_count = 0
        self.svg_depth = 0
        self.inline_word: InlineWord | None = None
        self.process_svg = False
        self.process_svg_animations = 0
        self.process_svg_durations: list[float] = []
        self.process_svg_benchmark = False

    def _image(self, src: str, svg_image: bool = False) -> None:
        self.result.images += 1
        if not src:
            self.result.error("图片缺少有效地址")
            return
        if not svg_image and (src.lower().startswith("data:image/svg+xml") or urlsplit(src).path.lower().endswith(".svg")):
            self.result.error("img 引用 SVG 不可靠且不会播放 SMIL，请整幅导出 GIF")
            return
        if svg_image:
            if self.stage == "api":
                self.result.error("SVG 内含图片图层，API 路径请先整幅导出 GIF 并上传")
            else:
                self.result.warn("SVG 内含图片图层：本地可解码也不能证明微信保留，优先整幅导出 GIF")
        if src.startswith("data:"):
            error = verify_data_uri(src)
            if error:
                self.result.error(error)
            if self.stage == "api":
                self.result.error("API 正文含 data URI：需先上传图片，替换为微信图片地址")
            return
        if self.stage == "api":
            if not wechat_image_url(src):
                self.result.error("API 正文图片并非已上传的微信图片地址")
        elif re.match(r"^https?://", src, re.I):
            if not wechat_image_url(src):
                self.result.warn("正文含非微信图片地址：进入草稿后须确认已上传并可显示")
        elif not src.startswith("#"):
            if not (self.file_dir / src).is_file():
                self.result.error(f"本地图片不存在：{src[:100]}")
            else:
                self.result.warn("正文含本地图片路径：进入草稿前须上传")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs = dict(attrs)
        style = attrs.get("style") or ""
        if self.inline_word is not None:
            self.inline_word.add_node(tag, attrs, len(self.stack))
        if tag == "svg":
            if self.svg_depth == 0:
                try:
                    height = float(attrs.get("height") or 0)
                except ValueError:
                    height = 0
                self.process_svg = bool(attrs.get("data-process-motion"))
                in_paragraph = any(parent == "p" for parent, _ in self.stack)
                inline_style = bool(re.search(r"(?:^|;)\s*display\s*:\s*inline-block\b", style, re.I))
                if not self.process_svg and (attrs.get("data-inline-motion") or (in_paragraph and (20 <= height <= 30 or inline_style))):
                    self.inline_word = InlineWord(attrs, len(self.stack) + 1, in_paragraph)
                self.process_svg_animations = 0
                self.process_svg_durations = []
                self.process_svg_benchmark = attrs.get("data-process-template") == "benchmark"
            for section in self.sections:
                section.svgs += 1
            self.svg_depth += 1
            self.result.svgs += 1
            self.result.warn("正文含原生 SVG：微信保留和动画必须在草稿中逐项核验")
        inside_svg = self.svg_depth > 0
        if inside_svg and tag in INLINE_ANIMATIONS:
            label = self.inline_word.label if self.inline_word else "未命名"
            attribute_name = html_attr(attrs, "attributeName") or ""
            parent_tag = self.stack[-1][0] if self.stack else ""
            if parent_tag == "path" and attribute_name in {"height", "width"}:
                self.result.error(
                    f"SVG 动画 {label} 在 path 上使用了无效的 "
                    f"{attribute_name} 动画；请改用 rect 或 animateTransform"
                )
            values = (attrs.get("values") or "").split(";") if attrs.get("values") else []
            key_times_value = html_attr(attrs, "keyTimes")
            key_splines_value = html_attr(attrs, "keySplines")
            key_times = key_times_value.split(";") if key_times_value else []
            key_splines = key_splines_value.split(";") if key_splines_value else []
            if values and key_times and len(values) != len(key_times):
                self.result.error(
                    f"SVG 动画 {label} 的 values 与 keyTimes 数量不一致"
                )
            if values and key_splines and len(values) - 1 != len(key_splines):
                self.result.error(
                    f"SVG 动画 {label} 的 values 与 keySplines 分段数不一致"
                )
            if html_attr(attrs, "calcMode") == "spline" and values and not key_splines:
                self.result.error(
                    f"SVG 动画 {label} 使用 spline 但缺少 keySplines"
                )
            if self.inline_word and self.require_emphasis and (not values or not key_times):
                self.result.error(f"行内动画 {label} 缺少 values 或 keyTimes")
            if key_times:
                try:
                    times = [float(item) for item in key_times]
                except ValueError:
                    self.result.error(
                        f"SVG 动画 {label} 的 keyTimes 无法解析"
                    )
                else:
                    if times[0] != 0 or any(
                        later < earlier
                        for earlier, later in zip(times, times[1:])
                    ) or any(not math.isfinite(item) or item < 0 or item > 1 for item in times):
                        self.result.error(
                            f"SVG 动画 {label} 的 keyTimes "
                            "必须从 0 开始、单调递增且在 0–1 之间"
                        )
                    if self.inline_word and self.require_emphasis and (times[-1] != 1 or any(left >= right for left, right in zip(times, times[1:]))):
                        self.result.error(f"行内动画 {label} 的 keyTimes 须严格递增至 1")
            self.process_svg_animations += 1
            self.process_svg_durations.append(smil_duration_seconds(attrs.get("dur")))
        if tag == "span" and not inside_svg:
            compact_style = style.replace(" ", "").lower()
            if "background:#c3f84a" in compact_style or "background-color:#c3f84a" in compact_style:
                self.result.highlights += 1
            if "linear-gradient" in compact_style and "#fce7a6" in compact_style:
                self.result.secondary_highlights += 1
        if tag in BAD_TAGS or (tag == "style" and not inside_svg):
            self.result.error(f"正文含不适合公众号的 <{tag}> 标签")
        if not inside_svg and ("class" in attrs or "id" in attrs):
            self.result.error("正文含 class/id，可能在微信编辑器中失效")
        if any(name.startswith("on") for name in attrs):
            self.result.error("正文含事件属性")
        if re.search(r"position\s*:\s*(fixed|absolute|sticky)|display\s*:\s*grid|var\s*\(\s*--", style, re.I):
            self.result.error("正文含不适合公众号的定位、grid 或 CSS 变量")
        if not inside_svg:
            for section in self.sections:
                if tag == "p":
                    section.paragraphs += 1
                elif tag == "img":
                    section.images += 1
                elif tag == "svg":
                    section.svgs += 1
                elif tag == "section":
                    section.nested_sections += 1
        if tag == "section" and not inside_svg:
            self.result.sections += 1
            is_root = not self.sections
            if is_root:
                self.root_count += 1
                left, right = css_sides(style, "padding")
                if not (is_expected_px(left, self.gutter) and is_expected_px(right, self.gutter)):
                    self.result.error(f"根容器左右 padding 应各为 {self.gutter}px；实际为 {left}/{right}")
                if not re.search(r"box-sizing\s*:\s*border-box", style, re.I):
                    self.result.error("根容器缺少 box-sizing:border-box")
                if self.require_typography:
                    declarations = css_declarations(style)
                    expected = {
                        "font-size": BODY_FONT_SIZE,
                        "font-weight": BODY_FONT_WEIGHT,
                        "line-height": BODY_LINE_HEIGHT,
                        "letter-spacing": BODY_LETTER_SPACING,
                        "color": BODY_COLOR,
                    }
                    actual = {key: declarations.get(key, "") for key in expected}
                    if actual != expected:
                        self.result.error(
                            "正文根容器排版必须固定为 17px、行高 2、字重 400、"
                            "#1C1F26、字距 0.3px"
                        )
            else:
                match = re.search(r"(?:^|;)\s*(?:max-)?width\s*:\s*([0-9.]+)%", style, re.I)
                if match and float(match.group(1)) < 100:
                    self.result.warn("子 section 宽度小于 100%，请确认没有额外缩窄正文")
            self.sections.append(SectionContext(style=style, root=is_root))
        if tag == "img":
            self._image(attrs.get("src") or "")
        if tag == "p" and not inside_svg and self.require_typography:
            declarations = css_declarations(style)
            font_size = declarations.get("font-size")
            if declarations.get("text-align") == "justify" and font_size not in {None, BODY_FONT_SIZE}:
                self.result.error(
                    "正文段落字号必须固定为 17px，不能缩小或覆盖为 13px、14px、15px、16px 等字号"
                )
            if declarations.get("text-align") == "justify" and font_size in {None, BODY_FONT_SIZE}:
                line_height = declarations.get("line-height")
                font_weight = declarations.get("font-weight")
                letter_spacing = declarations.get("letter-spacing")
                if line_height and line_height not in {"2", "2.0"}:
                    self.result.error("正文段落行高必须固定为 2")
                if font_weight:
                    try:
                        weight = float(font_weight)
                    except ValueError:
                        weight = 0
                    if 0 < weight < 400:
                        self.result.error("正文段落字重必须固定为 400")
                if letter_spacing and letter_spacing not in {"0.3px", ".3px"}:
                    self.result.error("正文段落字距必须固定为 0.3px")
        if tag == "image" and inside_svg:
            self._image(attrs.get("href") or attrs.get("xlink:href") or "", svg_image=True)
        leaf = tag == "span" and "leaf" in attrs
        if any(is_leaf for _, is_leaf in self.stack) and tag != "br":
            self.result.error("leaf span 内含子标签，应将样式与 leaf 分开")
        if tag not in VOID:
            self.stack.append((tag, leaf))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag == "section" and not self.svg_depth:
            if not self.sections:
                self.result.error("存在多余的 </section>")
            else:
                section = self.sections.pop()
                if not section.root:
                    for prop in ("padding", "margin"):
                        left, right = css_sides(section.style, prop)
                        if (not is_zero(left) or not is_zero(right)) and not (prop == "padding" and is_local_inset(section)):
                            self.result.error(f"子 section 出现横向 {prop}（{left}/{right}），会叠加正文留白")
        if tag == "svg" and self.svg_depth:
            if self.svg_depth == 1 and self.inline_word:
                word = self.inline_word
                if word.animations:
                    issues = word.issues()
                    if issues:
                        self.result.invalid_inline_animations += 1
                        log = self.result.error if self.require_emphasis else self.result.warn
                        for issue in issues:
                            log(f"行内动画 {word.label}：{issue}")
                    else:
                        self.result.inline_animations += 1
                        self.result.body_cjk_chars += len(word.label)
                else:
                    self.result.static_inline_svgs += 1
            if self.svg_depth == 1 and self.process_svg:
                if self.process_svg_benchmark:
                    self.result.benchmark_process_animations += 1
                if max(self.process_svg_durations, default=0) >= MIN_PROCESS_CYCLE_SECONDS:
                    self.result.process_animations += 1
                else:
                    self.result.short_process_animations += 1
            self.svg_depth -= 1
            if self.svg_depth == 0:
                self.inline_word = None
                self.process_svg = False
                self.process_svg_animations = 0
                self.process_svg_durations = []
                self.process_svg_benchmark = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data: str) -> None:
        if not self.svg_depth:
            self.result.body_cjk_chars += len(CJK.findall(data))
            for section in self.sections:
                section.text_length += len(data.strip())
        if self.svg_depth or not CJK.search(data) or not data.strip():
            return
        if not any(leaf for _, leaf in self.stack):
            self.result.error("正文中文存在未包裹在 <span leaf=\"\"> 中的文本")


def validate(
    content: str,
    file_dir: Path,
    stage: str = "local",
    gutter: int = 8,
    require_emphasis: bool = False,
    require_process_motion: bool = False,
    require_typography: bool = False,
) -> Result:
    result = Result()
    if re.search(r"\{\{[^{}]+\}\}", content):
        result.error("存在未替换的模板占位符")
    checker = Checker(result, file_dir, stage, gutter, require_emphasis, require_typography)
    try:
        checker.feed(content)
        checker.close()
    except Exception as exc:
        result.error(f"HTML 解析失败：{type(exc).__name__}")
    if checker.root_count != 1:
        result.error(f"正文需要一个根 section；实际发现 {checker.root_count} 个")
    if checker.sections:
        result.error(f"存在 {len(checker.sections)} 个未闭合的 section")
    if require_emphasis:
        (result.required_highlights, result.required_secondary_highlights,
         result.required_inline_animations) = editorial_minimums(result.body_cjk_chars)
        if result.highlights < result.required_highlights:
            result.error(
                f"绿色重点短语不足：正文 {result.body_cjk_chars} 个中文字符，"
                f"当前档位至少需要 {result.required_highlights} 处 #C3F84A 高亮"
            )
        if result.secondary_highlights < result.required_secondary_highlights:
            result.error(
                f"浅黄次重点不足：正文 {result.body_cjk_chars} 个中文字符，"
                f"当前档位至少需要 {result.required_secondary_highlights} 处下半部浅黄渐变"
            )
        if result.inline_animations < result.required_inline_animations:
            result.error(
                f"正文行内动画不足：正文 {result.body_cjk_chars} 个中文字符，"
                f"当前档位至少需要 {result.required_inline_animations} 个 23.4px 高、"
                f"{INLINE_CYCLE_SECONDS:g}s 循环的词位 SVG"
            )
    if require_process_motion:
        result.required_process_animations = process_motion_minimum(result.body_cjk_chars)
        if result.process_animations < result.required_process_animations:
            result.error(
                f"过程型大图不足：正文 {result.body_cjk_chars} 个中文字符，"
                f"当前档位至少需要 {result.required_process_animations} 个带 "
                f"data-process-motion 的大尺寸 SVG 动画"
            )
        if result.short_process_animations:
            result.error(
                f"{result.short_process_animations} 个过程型 SVG 动画时长不足 "
                f"{MIN_PROCESS_CYCLE_SECONDS:g}s，不能计入最低数量"
            )
    if result.benchmark_process_animations:
        result.error(
            f"{result.benchmark_process_animations} 个过程型大图仍是基准样片；"
            "最终文章必须按正文对象和业务状态重新绘制，并移除 data-process-template=\"benchmark\""
        )
    return result


def report(result: Result) -> None:
    print(
        f"检查：{result.sections} 个 section，{result.images} 个图片图层，"
        f"{result.svgs} 个 SVG（其中 {result.inline_animations} 个正文行内动画、"
        f"{result.invalid_inline_animations} 个不合词位规范、{result.static_inline_svgs} 个静态小尺寸 SVG），"
        f"{result.process_animations} 个过程型大图动画，"
        f"{result.benchmark_process_animations} 个基准样片，"
        f"{result.highlights} 处绿色重点、{result.secondary_highlights} 处浅黄次重点"
    )
    for item in result.errors:
        print(f"错误：{item}")
    for item in result.warnings:
        print(f"提醒：{item}")
    if result.required_highlights:
        print(
            f"重点与动画预检：正文 {result.body_cjk_chars} 个中文字符；"
            f"当前档位要求至少 {result.required_highlights} 处绿色重点、"
            f"{result.required_secondary_highlights} 处浅黄次重点、"
            f"{result.required_inline_animations} 个正文行内动画。"
        )
    if result.required_process_animations:
        print(f"过程图预检：当前档位要求至少 {result.required_process_animations} 个过程型大图动画。")
    if not result.errors:
        print("本地结构检查通过；微信草稿实际显示仍需核验。")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--stage", choices=("local", "api"), default="local")
    parser.add_argument("--gutter", type=int, default=8, help="根容器每侧像素；默认 8px，叠加微信页面自身留白")
    parser.add_argument(
        "--require-emphasis",
        action="store_true",
        help="按正文长度检查重点短语和 23.4px 高、4.4s 循环的行内词位 SVG 数量",
    )
    parser.add_argument(
        "--require-process-motion",
        action="store_true",
        help="文章含过程展示时，按正文长度要求 1/2/3 个过程型 SVG 大图动画",
    )
    parser.add_argument(
        "--require-typography",
        action="store_true",
        help="强制正文固定为 17px、行高 2、字重 400、#1C1F26、字距 0.3px",
    )
    args = parser.parse_args()
    if not 0 <= args.gutter <= 40:
        parser.error("--gutter 必须在 0–40 之间")
    try:
        content = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(str(exc))
    result = validate(
        content,
        args.file.resolve().parent,
        args.stage,
        args.gutter,
        require_emphasis=args.require_emphasis,
        require_process_motion=args.require_process_motion,
        require_typography=args.require_typography,
    )
    report(result)
    sys.exit(1 if result.errors else 0)


if __name__ == "__main__":
    main()
