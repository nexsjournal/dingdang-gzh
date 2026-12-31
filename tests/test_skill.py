#!/usr/bin/env python3
"""覆盖曾出现的边距、SVG 图片和草稿边界问题。无需微信账号。"""

from __future__ import annotations

import contextlib
import base64
import importlib.util
import io
import os
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import render_svg_gif
import render_inline_code
import create_cat_diagram
import create_process_motion
import analyze_reference_inline_svg
import check_article_voice
import embed_cat_divider
import embed_header
import sync_inline_motion
import validate_gzh_html
import wechat_draft


INLINE_ASSETS = ROOT / "assets/inline-svg-words"


def inline_asset(word: str) -> str:
    return (INLINE_ASSETS / f"{word}.svg").read_text(encoding="utf-8").strip()


EDITORIAL_REQUIREMENTS = "".join(
    '<p><span style="background:#C3F84A;"><span leaf="">重点</span></span>'
    + inline_asset(word) + '</p>'
    for word in ("图标", "收音机", "准备素材")
) + (
    '<p><span style="background:linear-gradient(rgba(255,255,255,0) 58%,#FCE7A6 58%);'
    'padding:0 2px;font-weight:600;color:#152641;"><span leaf="">次重点一</span></span></p>'
    '<p><span style="background:linear-gradient(rgba(255,255,255,0) 58%,#FCE7A6 58%);'
    'padding:0 2px;font-weight:600;color:#152641;"><span leaf="">次重点二</span></span></p>'
    '<p><span style="background:linear-gradient(rgba(255,255,255,0) 58%,#FCE7A6 58%);'
    'padding:0 2px;font-weight:600;color:#152641;"><span leaf="">次重点三</span></span></p>'
)


def article(inner: str, padding: int = 8, editorial: bool = False) -> str:
    return (f'<section style="padding:0 {padding}px;box-sizing:border-box;">'
            f'<p><span leaf="">正文</span></p>{inner}'
            f'{EDITORIAL_REQUIREMENTS if editorial else ""}</section>')


class LayoutTests(unittest.TestCase):
    def test_latest_sample_is_the_default_production_entry(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        metadata = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        sample = ROOT / "examples/口播剪辑样例"
        for reference in (
            "examples/口播剪辑样例/preview.html",
            "examples/口播剪辑样例/article.md",
            "examples/口播剪辑样例/article_dingdang-gzh.html",
            "examples/口播剪辑样例/meta.md",
        ):
            self.assertIn(reference, skill)
        self.assertIn("所有**新文章**", skill)
        self.assertIn("旧动画资产仅用于历史组件辨识和旧稿维护", skill)
        self.assertIn("十五秒口播", metadata)
        for filename in ("preview.html", "article.md", "article_dingdang-gzh.html", "meta.md"):
            self.assertTrue((sample / filename).is_file())

    def test_inline_svg_text_matches_seventeen_px_body_and_25d(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "inline_svg_engine", ROOT / "output/inline-svg-demo/engine.py"
        )
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        engine = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(engine)
        self.assertEqual(
            (engine.TEXT_SIZE, engine.TEXT_STEP, engine.TEXT_BASELINE),
            (17.0, 17.0, 17.0),
        )
        self.assertEqual((engine.BOX_HEIGHT, engine.VERTICAL_ALIGN), (23.4, -6.1))
        self.assertEqual(
            [engine.width_for_text(word) for word in ("图标", "文件夹", "绘本故事")],
            [33, 49, 64],
        )

        guide = (ROOT / "references/inline-svg-animation.md").read_text(encoding="utf-8")
        standard = (ROOT / "output/inline-svg-demo/STANDARD.md").read_text(encoding="utf-8")
        preview = (ROOT / "output/inline-svg-demo/preview.template.html").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        metadata = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("首帧词字固定按 **17px 字面、17px 步进**生成", skill)
        self.assertIn("首帧字形同为 17px", metadata)
        self.assertIn("`17px` 正文、`34px` 行高", guide)
        self.assertIn("17px 字面、17px 步进", guide)
        self.assertIn("`y=2.9–18.8`", guide)
        self.assertIn("## 立体是硬要求", guide)
        self.assertIn("data-inline-depth=\"2.5d\"", guide)
        self.assertNotIn("参考基准约 14px 字面、14.5px 字距", guide)
        self.assertIn("字形固定为 17px 字面、17px 步进", standard)
        self.assertNotIn("字形约 14 px", standard)
        self.assertIn(
            "font-size: 17px; font-weight: 400; line-height: 34px; letter-spacing: 0.3px;",
            preview,
        )
        asset = (ROOT / "assets/inline-svg-words/文件夹.svg").read_text(encoding="utf-8")
        self.assertIn('data-inline-depth="2.5d"', asset)
        stripped = inline_asset("文件夹").replace(' data-inline-depth="2.5d"', "")
        result = validate_gzh_html.validate(article(f"<p>{stripped}</p>"), ROOT, require_emphasis=True)
        self.assertTrue(any("data-inline-depth" in message for message in result.errors), result.errors)

    def test_cover_is_generated_by_imagegen_with_text(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        guide = (ROOT / "references/cover-generation.md").read_text(encoding="utf-8")
        media = (ROOT / "references/media-and-animation.md").read_text(encoding="utf-8")
        draft = (ROOT / "references/draft-workflow.md").read_text(encoding="utf-8")
        metadata = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")

        self.assertIn("[封面生成规范](references/cover-generation.md)", skill)
        self.assertIn("imagegen", metadata)
        for phrase in ("image_gen.imagegen", "完整位图", "图像模型直接画出", "无字底图", "禁止"):
            self.assertIn(phrase, guide)
        for method in ("HTML/CSS", "SVG", "Canvas", "Pillow"):
            self.assertIn(method, guide)
            self.assertIn(method, skill)
        self.assertIn("referenced_image_paths", guide)
        self.assertIn("assets/cover-style-reference.png", guide)
        for phrase in ("猫咪动作从本文推导", "动作库", "不复制它的构图、坐姿", "视为不合格，重出"):
            self.assertIn(phrase, guide)
        self.assertIn("不得沿用“坐桌前对着笔记本电脑”的默认姿势", skill)
        for phrase in ("1:1 小方图", "画面最右侧", "x≈1101–1920"):
            self.assertIn(phrase, guide)
        self.assertIn("把裁切位置调到最右侧", draft)
        self.assertIn("不能指定 1:1 小方图的裁切位置", draft)
        self.assertIn("1:1 方图裁切位置与缩略图核验结果", skill)
        self.assertIn("最多尝试 3 个完整版本", guide)
        self.assertIn("不得用叠字兜底", guide)
        self.assertIn("[封面生成规范](cover-generation.md)", media)
        self.assertIn("[封面生成规范](cover-generation.md)", draft)

    def test_writing_style_requires_total_part_total_and_voice_pass(self) -> None:
        style = (ROOT / "references/writing-style.md").read_text(encoding="utf-8")
        benchmarks = (ROOT / "references/writing-benchmarks.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        draft_workflow = (ROOT / "references/draft-workflow.md").read_text(encoding="utf-8")
        for phrase in (
            "## 写前 3 问补毛边",
            "## 常用叙事三拍",
            "看到 → 想试 → 做出来 → 先看东西",
            "## 总分总",
            "## 作者声线",
            "## 真人语料金标准",
            "## 高 perplexity / burstiness",
            "## 默认剔除的 AI 模板",
            "不是 A，而是 B",
            "第二代 AI 味",
            "客服 / 法务式免责腔",
            "check_article_voice.py",
        ):
            self.assertIn(phrase, style)
        self.assertIn("程序员鱼皮", benchmarks)
        self.assertIn("check_article_voice.py", skill)
        self.assertIn("check_article_voice.py", draft_workflow)
        self.assertIn("总分总", skill)
        self.assertIn("看到 → 想试 → 做出来 → 先看东西", skill)

    def test_reference_and_custom_inline_motion_assets_are_available(self) -> None:
        analysis = (ROOT / "references/reference-inline-motion-analysis.md").read_text(encoding="utf-8")
        cases = (ROOT / "references/custom-inline-motion-cases.md").read_text(encoding="utf-8")
        preview = (ROOT / "examples/reference-inline-motion.html").read_text(encoding="utf-8")
        blue_preview = (ROOT / "examples/blue-keyword-motion.html").read_text(encoding="utf-8")
        self.assertIn("reference-07-jianying.svg", analysis)
        self.assertIn("custom-voice-cut.svg", cases)
        self.assertEqual(preview.count("data-reference-inline-motion="), 9)
        self.assertEqual(preview.count("data-custom-inline-motion="), 14)
        for keyword in (
            "keyword-storybook", "keyword-folder", "keyword-still-frame", "keyword-rainy-night",
            "keyword-fantasy-scene", "keyword-dragon-ball", "keyword-preview", "keyword-miniature-world",
        ):
            self.assertIn(f'data-custom-inline-motion="{keyword}"', preview)
            keyword_source = (ROOT / "assets/custom-inline-motion" / f"{keyword}.svg").read_text(encoding="utf-8")
            self.assertNotIn("currentColor", keyword_source)
            self.assertIn(keyword, blue_preview)
        self.assertEqual(blue_preview.count("data-inline-motion="), 8)

        reports = [
            analyze_reference_inline_svg.analyze(path)
            for path in sorted((ROOT / "assets/reference-inline-motion").glob("*.svg"))
        ]
        self.assertEqual(len(reports), 9)
        self.assertGreaterEqual(min(item["animationNodes"] for item in reports), 35)
        self.assertGreaterEqual(min(item["animateTransformNodes"] for item in reports), 30)

        for path in sorted((ROOT / "assets/custom-inline-motion").glob("*.svg")):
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
            opacity = [node for node in animations if node.get("attributeName") == "opacity"]
            self.assertGreaterEqual(len(animations), 16, path.name)
            self.assertGreaterEqual(len(transforms), 4, path.name)
            self.assertGreaterEqual(len(opacity), 8, path.name)
            for node in animations:
                values = (node.get("values") or "").split(";") if node.get("values") else []
                key_times = (node.get("keyTimes") or "").split(";") if node.get("keyTimes") else []
                key_splines = (node.get("keySplines") or "").split(";") if node.get("keySplines") else []
                if values and key_times:
                    self.assertEqual(len(values), len(key_times), path.name)
                if values and key_splines:
                    self.assertEqual(len(values) - 1, len(key_splines), path.name)
        custom_counts = [
            sum(
                node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
                for node in ET.parse(path).getroot().iter()
            )
            for path in sorted((ROOT / "assets/custom-inline-motion").glob("*.svg"))
        ]
        self.assertGreaterEqual(min(custom_counts), 47)

    def test_inline_svg_checkmarks_are_semantic_not_default(self) -> None:
        guide = (ROOT / "references/inline-svg-animation.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        builder = (ROOT / "scripts/build_keyword_inline_motion.py").read_text(encoding="utf-8")
        for content in (guide, skill):
            for phrase in ("绿色对号", "默认", "验证", "通过", "勾选", "左上角"):
                self.assertIn(phrase, content)
        self.assertNotIn("def check(", builder)
        self.assertNotIn("fade(check(", builder)
        for name in (
            "keyword-storybook.svg",
            "keyword-folder.svg",
            "keyword-still-frame.svg",
            "keyword-rainy-night.svg",
            "keyword-fantasy-scene.svg",
            "keyword-dragon-ball.svg",
            "keyword-preview.svg",
            "keyword-miniature-world.svg",
        ):
            asset = (ROOT / "assets/custom-inline-motion" / name).read_text(encoding="utf-8")
            self.assertNotIn('fill="#078168"', asset)
            self.assertNotIn('fill="#087E68"', asset)

    def test_full_preview_uses_current_header_and_cat_divider(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        fragments = []
        for module in (embed_header, embed_cat_divider):
            output = io.StringIO()
            with mock.patch.object(sys, "argv", [module.__name__ + ".py"]), contextlib.redirect_stdout(output):
                module.main()
            fragments.append(output.getvalue().strip())
        for fragment in fragments:
            self.assertIn(fragment, sample)
        self.assertLess(sample.index('alt="微笑的围巾三花猫头像"'), sample.index('人造人十号 · 你的AI学习搭子'))
        self.assertEqual(sample.count('人造人十号 · 你的AI学习搭子'), 1)
        self.assertNotIn('alt="人造人十号头像"', sample)
        self.assertNotIn('如果这篇对你有帮助', sample)
        self.assertIn("{{结尾猫咪分隔}}", template)
        self.assertIn("冒出来，就先把它记下来", sample)
        self.assertIn('data-inline-motion="idea"', sample)

    def test_extended_sample_and_template_have_no_decorative_footer(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        for text in ("✓", "核对图片和来源", "核对重点", "进度", "[灵感]", "FORMULA", "FLOW", "GALLERY", "人造人十号 · 你的AI学习搭子"):
            self.assertIn(text, sample)
        self.assertGreaterEqual(sample.count("[灵感]"), 2)
        self.assertNotIn("THANKS FOR READING", sample + template)
        self.assertIn('data-header-cats="true"', sample)
        self.assertNotIn("cat-three-stages", sample)
        self.assertNotIn("text-decoration:line-through", sample)
        for image in ("reading-time.png", "idea-flow.png"):
            self.assertTrue((ROOT / "examples/images" / image).is_file())

    def test_highlight_and_table_use_stable_rounded_styles(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        highlight = (
            "display:inline-block;max-width:100%;box-sizing:border-box;"
            "vertical-align:baseline;background:#C3F84A;color:#152641;"
            "font-weight:700;line-height:1.65;padding:0 4px;border-radius:4px;"
            "margin:0 1px;white-space:normal;"
        )
        self.assertIn(highlight, sample)
        self.assertIn(highlight, template)
        self.assertNotIn("background:#C3F84A;padding:0 3px", sample + template)

        self.assertIn(
            "margin:14px 0 24px;border:1px solid #DCE6EF;"
            "border-radius:10px;overflow:hidden;box-sizing:border-box",
            sample,
        )
        self.assertIn("border-radius:10px 10px 0 0;overflow:hidden", sample)
        self.assertIn("border-radius:0 0 10px 10px;overflow:hidden", sample)

    def test_dark_code_blocks_and_gradient_secondary_emphasis(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        self.assertIn("{{浅黄渐变次重点（按计划多处）}}", template)
        self.assertIn("{{深色代码块（可选）}}", template)
        for label in ("TEXT", "MARKDOWN", "PYTHON"):
            self.assertIn(f'<span leaf="">{label}</span>', sample)
        for style in (
            "background:#0B1220;border:1px solid #243044;border-radius:10px",
            "background:#111B2B;border-bottom:1px solid #26354E",
            "font-family:SFMono-Regular,Menlo,Consolas,monospace",
            "color:#5AB0FF",
            "color:#5EE6D0",
            "color:#FFA45C",
            "background:linear-gradient(rgba(255,255,255,0) 58%,#FCE7A6 58%)",
            "padding:0 2px;font-weight:600;color:#152641",
        ):
            self.assertIn(style, sample)
        self.assertNotIn("text-decoration-style:wavy", sample + template)
        self.assertNotIn("background:#F4F7FA", sample)
        result = validate_gzh_html.validate(sample, ROOT / "examples", gutter=0)
        self.assertFalse(result.errors, result.errors)
        self.assertGreaterEqual(result.secondary_highlights, 4)
        self.assertIn('data-inline-motion="journey-strip"', sample)
        self.assertIn('width="172.67" height="28"', sample)

    def test_inline_code_and_keycaps_use_confirmed_style(self) -> None:
        keycaps = render_inline_code.render_inline_code("⌥⇧Q")
        self.assertTrue(
            keycaps.startswith(
                '<span style="display:inline-block;white-space:nowrap;'
                'vertical-align:baseline;margin:0 1px;">'
            )
        )
        self.assertEqual(keycaps.count("min-width:18px"), 3)
        self.assertEqual(keycaps.count("border-bottom:2px solid #AFBECC"), 3)
        self.assertIn(">⌥</span>", keycaps)
        self.assertIn(">⇧</span>", keycaps)
        self.assertIn(">Q</span>", keycaps)
        self.assertEqual(keycaps.count("margin-right:2px"), 2)
        self.assertNotIn("font-size:13px;background:#EEF3F8", keycaps)

        inline_code = render_inline_code.render_inline_code("python3 --version")
        self.assertIn("font-size:13px;background:#EEF3F8", inline_code)
        self.assertIn("padding:1px 5px", inline_code)
        self.assertNotIn("min-width:18px", inline_code)

        guide = (ROOT / "references/extended-components.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("行内代码与快捷键", guide)
        self.assertIn("border-bottom:2px solid #AFBECC", guide)
        self.assertIn("render_inline_code.py", guide)
        self.assertIn("纯键盘快捷键", skill)

    def test_body_typography_uses_reference_rhythm(self) -> None:
        sample = (ROOT / "examples/口播剪辑样例/article_dingdang-gzh.html").read_text(encoding="utf-8")
        preview = (ROOT / "examples/口播剪辑样例/preview.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        style = (
            "color:#1C1F26;font-size:17px;font-weight:400;"
            "line-height:2;letter-spacing:0.3px;"
        )
        self.assertIn(style, sample)
        self.assertIn(style, preview)
        self.assertIn(style, template)
        self.assertIn(
            "margin:0 0 20px;font-size:17px;font-weight:400;line-height:2;letter-spacing:0.3px;",
            template,
        )
        self.assertIn("padding:0 8px;box-sizing:border-box", sample + preview + template)
        self.assertNotIn("font-size:14px;font-weight:350;line-height:1.9", sample + preview + template)

    def test_chapter_number_stays_gray_and_title_uses_theme_blue(self) -> None:
        sample = (ROOT / "examples/口播剪辑样例/article_dingdang-gzh.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        self.assertTrue((ROOT / "assets/chapter-numbers/01.png").is_file())
        self.assertFalse((ROOT / "assets/chapter-numbers-blue").exists())
        self.assertIn("margin:36px 0 28px", template)
        self.assertIn("font-size:18px;font-weight:800;color:#136CFC", template)
        self.assertIn("margin:36px 0 28px", sample)
        self.assertIn("margin:76px 0 28px", sample)
        self.assertIn("font-size:18px;font-weight:800;color:#136CFC", sample)
        self.assertIn('data-inline-depth="2.5d"', sample)

    def test_fixed_body_typography_is_enforced(self) -> None:
        fixed = (
            '<section style="width:100%;max-width:677px;margin:0 auto;padding:0 8px;'
            'box-sizing:border-box;color:#1C1F26;font-size:17px;font-weight:400;'
            'line-height:2;letter-spacing:0.3px;">'
            '<p style="margin:0 0 20px;font-size:17px;font-weight:400;line-height:2;'
            'letter-spacing:0.3px;text-align:justify;"><span leaf="">正文</span></p></section>'
        )
        self.assertFalse(
            validate_gzh_html.validate(fixed, ROOT, require_typography=True).errors
        )
        smaller = (
            fixed.replace("font-size:17px", "font-size:16px", 1)
            .replace("font-weight:400", "font-weight:350")
            .replace("line-height:2;", "line-height:1.9;")
            .replace("letter-spacing:0.3px", "letter-spacing:0.5px")
        )
        result = validate_gzh_html.validate(smaller, ROOT, require_typography=True)
        self.assertTrue(any("17px" in message for message in result.errors), result.errors)
        self.assertTrue(any("行高" in message for message in result.errors), result.errors)
        paragraph16 = fixed.replace(
            '<p style="margin:0 0 20px;font-size:17px;',
            '<p style="margin:0 0 20px;font-size:16px;',
            1,
        )
        result = validate_gzh_html.validate(paragraph16, ROOT, require_typography=True)
        self.assertTrue(any("正文段落字号必须固定为 17px" in message for message in result.errors), result.errors)

    def test_unordered_list_leading_labels_use_theme_blue(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        template = (ROOT / "assets/template-dingdang-gzh.html").read_text(encoding="utf-8")
        self.assertIn("{{带蓝色字段名的无序列表（可选）}}", template)
        for label, body in (
            ("Iconify：", "聚合多个开源图标库"),
            ("SVGRepo：", "零散 SVG 素材"),
            ("LobeHub：", "AI 模型和产品 logo"),
            ("TheSVG：", "品牌 logo 分类清楚"),
        ):
            self.assertIn(
                f'<strong style="color:#136CFC;font-weight:700;"><span leaf="">{label}</span></strong>'
                f'<span leaf="">{body}',
                sample,
            )
        self.assertGreaterEqual(
            sample.count('<strong style="color:#136CFC;font-weight:700;"><span leaf="">'),
            4,
        )

    def test_browser_work_uses_ego_browser_before_interactive_fallbacks(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        draft_workflow = (ROOT / "references/draft-workflow.md").read_text(encoding="utf-8")
        input_formats = (ROOT / "references/input-formats.md").read_text(encoding="utf-8")
        for content in (skill, draft_workflow, input_formats):
            self.assertIn("$ego-browser", content)
        self.assertIn("ego-browser skill", skill)
        self.assertIn("必须先加载并使用 `$ego-browser`", skill)
        self.assertIn("每次新的公众号文章或新的浏览器目标都要新建独立 TaskSpace", skill)
        self.assertIn('taskSpace("公众号：<文章短标题>")', skill)
        self.assertIn("taskSpaceId", skill)
        self.assertIn("Playwright/headless Chromium 仅用于本地确定性渲染", skill)
        self.assertIn('taskSpace("公众号：<文章短标题>")', draft_workflow)
        self.assertIn("await task.finish({ keep: [] })", draft_workflow)
        self.assertIn("不要改用 Codex in-app Browser、Chrome、系统内置浏览器或 Playwright 操作后台", draft_workflow)

    def test_root_adds_eight_pixels_to_platform_gutter(self) -> None:
        self.assertFalse(validate_gzh_html.validate(article(''), ROOT).errors)
        self.assertTrue(any("根容器" in x for x in validate_gzh_html.validate(article('', 16), ROOT).errors))
        self.assertFalse(validate_gzh_html.validate(article('', 16), ROOT, gutter=16).errors)
        preview = (ROOT / "assets/preview-template.html").read_text(encoding="utf-8")
        self.assertIn("#article-content{padding:0 16px}", preview)

    def test_extra_horizontal_gutter_and_unclosed_sections_are_errors(self) -> None:
        content = article('<section style="padding:0 14px;"><p><span leaf="">内容</span></p></section>', 12)
        result = validate_gzh_html.validate(content, ROOT)
        self.assertTrue(any("根容器" in x for x in result.errors))
        self.assertTrue(any("子 section" in x for x in result.errors))
        broken = validate_gzh_html.validate(article('<section><p><span leaf="">内容</span></p>'), ROOT)
        self.assertTrue(any("未闭合" in x for x in broken.errors))

    def test_reference_components_keep_local_insets_without_narrowing_body(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        result = validate_gzh_html.validate(sample, ROOT / "examples", gutter=0)
        self.assertFalse(result.errors, result.errors)
        too_wide = sample.replace("padding:5px;box-sizing:border-box", "padding:15px;box-sizing:border-box", 1)
        result = validate_gzh_html.validate(too_wide, ROOT / "examples")
        self.assertTrue(any("子 section" in message for message in result.errors))
        quote_with_nested_body = article('<section style="border-left:1px solid blue;padding-left:14px;"><section><p><span leaf="">内容</span></p></section></section>')
        result = validate_gzh_html.validate(quote_with_nested_body, ROOT)
        self.assertTrue(any("子 section" in message for message in result.errors))

    def test_recent_article_style_svg_image_cannot_pass_api_preflight(self) -> None:
        source = (ROOT / "assets/reference-svg/ego-social-autofill.svg").read_text(encoding="utf-8")
        local = validate_gzh_html.validate(article(source), ROOT)
        self.assertFalse(local.errors, local.errors)
        self.assertTrue(any("SVG 内含图片" in x for x in local.warnings))
        api = validate_gzh_html.validate(article(source), ROOT, stage="api")
        self.assertTrue(any("SVG 内含图片" in x for x in api.errors))

    def test_image_sources_and_truncated_data_are_rejected(self) -> None:
        bad = validate_gzh_html.validate(article('<img src="data:image/png;base64,AAAA">'), ROOT)
        self.assertTrue(any("解码" in x for x in bad.errors))
        invalid_api = validate_gzh_html.validate(article('<img src="https://example.com/a.png">'), ROOT, "api")
        self.assertTrue(any("微信图片地址" in x for x in invalid_api.errors))
        valid_api = validate_gzh_html.validate(article('<img src="https://mmbiz.qpic.cn/mmbiz_png/a/0">'), ROOT, "api")
        self.assertFalse(valid_api.errors, valid_api.errors)
        self.assertFalse(validate_gzh_html.wechat_image_url("https://mmbiz.qpic.cn.example.com/a"))
        svg_img = validate_gzh_html.validate(article('<img src="https://example.com/animated.svg">'), ROOT)
        self.assertTrue(any("不会播放 SMIL" in x for x in svg_img.errors))


class SvgTests(unittest.TestCase):
    def test_article_voice_checker_catches_formula_copy_and_accepts_spoken_rhythm(self) -> None:
        formulaic = (
            "# 标题\n\n"
            "这不是一次工具升级，而是创作门槛的重构。随着模型能力的提升，"
            "内容生产正在被重新定义。值得注意的是，真正重要的是找到自己的表达。"
        )
        report = check_article_voice.analyze_text(formulaic)
        labels = {hit.label for hit in report.template_hits}
        self.assertIn("不是A，而是B", labels)
        self.assertTrue(report.warnings)

        gen2 = (
            "# 标题\n\n"
            "这个等待时间只是大致体感，没有严格计时，具体耗时也会因任务和网络环境不同而变化。"
            "生成完还是建议逐张看一下。现在门槛低得有点不真实，说不定，它也会变成你会一直用下去的东西。"
        )
        gen2_report = check_article_voice.analyze_text(gen2)
        self.assertTrue(gen2_report.disclaimer_hits)
        self.assertTrue(gen2_report.gen2_hits)
        self.assertTrue(any("免责补丁" in w for w in gen2_report.warnings))
        self.assertTrue(any("第二代 AI 味" in w for w in gen2_report.warnings))

        overacting = (
            "# 标题\n\n"
            "还有一个很私人的原因，于是心里一动。我就在旁边当测试兼产品经理，"
            "用着别扭就甩回去让它改，最后把应用送上了商店。"
        )
        overacting_report = check_article_voice.analyze_text(overacting)
        overacting_labels = {hit.label for hit in overacting_report.gen2_hits}
        self.assertIn("叙事套话·心里一动", overacting_labels)
        self.assertIn("翻译腔·很私人的原因", overacting_labels)
        self.assertIn("装活人套话·不务正业/甩回去改", overacting_labels)
        self.assertIn("戏剧化动词·落进/送上商店", overacting_labels)
        self.assertTrue(overacting_report.warnings)

        natural_contrast = (
            "前两天领了 1200 积分试了一下。好嘛，但操作的时候就不是只修改图片局部了，"
            "而是让你重新创作一个 IP 形象，这个流程就会很奇怪。"
        )
        natural_report = check_article_voice.analyze_text(natural_contrast)
        self.assertFalse(natural_report.template_hits)
        self.assertFalse(natural_report.gen2_hits)

        spoken = (
            "说实话，我本来只是想试一下新模型。半小时后，一本能滚动翻页的绘本已经跑起来了。\n\n"
            "建模、打光、排镜头，我一样没学。以前这种画面得折腾很久；"
            "现在我还是不会，但东西已经做出来了。"
        )
        report = check_article_voice.analyze_text(spoken)
        self.assertFalse(report.template_hits)
        self.assertGreater(report.first_person_per_1000, 0)
        self.assertGreater(report.spoken_markers, 0)

        prose, headings = check_article_voice.markdown_to_prose(
            "# 标题\n\n![配图](cat.png)\n\n[参考链接](https://example.com)\n\n正文。"
        )
        self.assertEqual(headings, 1)
        self.assertIn("参考链接", prose)
        self.assertNotIn("cat.png", prose)

    def test_watercolor_mascot_assets_are_transparent_cutouts(self) -> None:
        for name in ("mascot-white-mittens.png", "mascot-think.png", "mascot-work.png",
                     "mascot-peek.png", "mascot-point.png"):
            path = ROOT / "assets/mascot" / name
            with Image.open(path) as png:
                image = png.convert("RGBA")
                self.assertGreaterEqual(max(image.size), 1100, name)
                alpha = image.getchannel("A")
                self.assertEqual(alpha.getextrema()[0], 0, name)
                self.assertGreaterEqual(alpha.getextrema()[1], 245, name)
                alpha_box = alpha.point(lambda p: 255 if p > 8 else 0).getbbox()
                self.assertIsNotNone(alpha_box, name)
                self.assertGreater(alpha_box[2] - alpha_box[0], image.width * 0.65, name)
                self.assertGreater(alpha_box[3] - alpha_box[1], image.height * 0.75, name)

    def test_svg_inlines_relative_images_and_rejects_network(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "cat.png").write_bytes((ROOT / "assets/mycat.png").read_bytes())
            svg = root / "a.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><image href="cat.png"/></svg>', encoding="utf-8")
            markup, width, height = render_svg_gif.prepare_svg(svg)
            self.assertIn("data:image/png;base64,", markup)
            self.assertEqual((width, height), (10, 10))
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><image href="https://example.com/a.png"/></svg>', encoding="utf-8")
            with self.assertRaises(ValueError):
                render_svg_gif.prepare_svg(svg)

    def test_smiling_cat_head_uses_square_transparent_frames(self) -> None:
        asset_dir = ROOT / "assets/mascot/pixel-cat"
        root = ET.parse(asset_dir / "pixel-cat-smile-head.svg").getroot()
        self.assertEqual(root.get("viewBox"), "0 0 84 84")
        self.assertEqual((root.get("width"), root.get("height")), ("96", "96"))
        self.assertEqual(len([node for node in root.iter() if node.get("data-head-frame")]), 4)
        self.assertFalse(any(node.tag.rsplit("}", 1)[-1] in {"image", "script"} for node in root.iter()))
        frames = [Image.open(asset_dir / f"head-frames/frame-{index:02}.png").convert("RGBA")
                  for index in range(1, 5)]
        self.assertEqual(len({frame.tobytes() for frame in frames}), 4)
        self.assertTrue(all(frame.size == (168, 168) and frame.getchannel("A").getextrema() == (0, 255)
                            for frame in frames))
        with Image.open(asset_dir / "pixel-cat-smile-head.gif") as gif:
            self.assertEqual(gif.n_frames, 6)
            self.assertEqual(gif.info.get("loop"), 0)
            total = 0
            for index, source in enumerate((0, 1, 2, 3, 2, 1)):
                gif.seek(index)
                total += gif.info.get("duration", 0)
                composited = Image.new("RGBA", gif.size)
                composited.alpha_composite(gif.convert("RGBA"))
                expected = Image.new("RGBA", gif.size)
                expected.alpha_composite(frames[source])
                self.assertEqual(composited.tobytes(), expected.tobytes())
            self.assertEqual(total, 2400)

    def test_cat_divider_defaults_to_static_png_and_preserves_optional_legacy_formats(self) -> None:
        asset_dir = ROOT / "assets/mascot/pixel-cat"
        for args in ([], ["--format", "svg"], ["--format", "gif", "--size", "80"]):
            output = io.StringIO()
            with mock.patch.object(sys, "argv", ["embed_cat_divider.py", *args]), contextlib.redirect_stdout(output):
                embed_cat_divider.main()
            fragment = output.getvalue()
            if args and args[1] == "gif":
                encoded = fragment.split("data:image/gif;base64,", 1)[1].split('"', 1)[0]
                self.assertEqual(base64.b64decode(encoded), (asset_dir / "pixel-cat-smile-head.gif").read_bytes())
                self.assertIn("width:80px;height:80px", fragment)
            elif args:
                self.assertIn('data-pixel-cat-head="true"', fragment)
                self.assertIn("width:120px;height:120px", fragment)
            else:
                encoded = fragment.split("data:image/png;base64,", 1)[1].split('"', 1)[0]
                image = ROOT / "assets/mascot/mascot-divider-head.png"
                self.assertEqual(base64.b64decode(encoded), image.read_bytes())
                with Image.open(image) as png:
                    self.assertGreater(png.width, png.height)
                    self.assertEqual(png.getchannel("A").getextrema()[0], 0)
                self.assertIn('alt="微笑的围巾三花猫头像"', fragment)
                self.assertIn("width:120px;height:auto", fragment)
            self.assertIn('人造人十号 · 你的AI学习搭子', fragment)
            result = validate_gzh_html.validate(article(fragment), ROOT)
            self.assertFalse(result.errors, result.errors)

    def test_header_has_matching_dimensions_and_complete_animation(self) -> None:
        root = ET.parse(ROOT / "assets/article-header.svg").getroot()
        self.assertEqual(root.get("viewBox"), "0 0 800 128")
        self.assertEqual([node.get("data-icon") for node in root.iter() if node.get("data-icon")],
                         ["大模型", "芯片", "Skill", "电脑", "手机", "智能体"])
        self.assertEqual(len([node for node in root.iter() if node.get("data-title-glyph")]), 8)
        self.assertEqual(len([node for node in root.iter() if node.get("data-header-cats")]), 1)
        self.assertFalse(any(node.tag.rsplit("}", 1)[-1] == "image" for node in root.iter()))
        self.assertFalse(any(node.get("data-tail-frame") for node in root.iter()))
        with Image.open(ROOT / "assets/article-header-pixel.gif") as new:
            self.assertEqual(new.size, (800, 128))
            self.assertGreater(new.n_frames, 5)
            durations = []
            stages = set()
            cat_pixels = []
            timestamp = 0
            for index in range(new.n_frames):
                new.seek(index)
                duration = new.info.get("duration", 0)
                durations.append(duration)
                if any(timestamp <= sample < timestamp + duration for sample in (300, 900, 1800, 3900, 5000, 8800)):
                    stages.add(new.convert("RGB").crop((120, 0, 800, 128)).tobytes())
                if any(timestamp <= sample < timestamp + duration for sample in (0, 400, 800, 1200)):
                    crop = new.convert("RGB").crop((20, 4, 132, 123))
                    raw = crop.tobytes()
                    cat_pixels.append(sum(
                        max(abs(raw[index] - 247), abs(raw[index + 1] - 251), abs(raw[index + 2] - 255)) > 12
                        for index in range(0, len(raw), 3)
                    ))
                timestamp += duration
            self.assertEqual(sum(durations), 9600)
            self.assertEqual(len(stages), 6)
            self.assertTrue(all(count > 1500 for count in cat_pixels), cat_pixels)

    def test_header_embedding_uses_new_svg_by_default_and_new_gif_as_fallback(self) -> None:
        for args in ([], ["--format", "gif"]):
            out = io.StringIO()
            with mock.patch.object(sys, "argv", ["embed_header.py", *args]), contextlib.redirect_stdout(out):
                embed_header.main()
            fragment = out.getvalue()
            if args:
                encoded = fragment.split("data:image/gif;base64,", 1)[1].split('"', 1)[0]
                self.assertEqual(base64.b64decode(encoded), (ROOT / "assets/article-header-pixel.gif").read_bytes())
            else:
                self.assertIn('data-header-cats="true"', fragment)
                self.assertIn('viewBox="0 0 800 128"', fragment)
                self.assertNotIn("<image", fragment)

    def test_inline_example_retains_plain_text(self) -> None:
        content = (ROOT / "examples/inline-semantic-animation.html").read_text(encoding="utf-8")
        result = validate_gzh_html.validate(content, ROOT / "examples", gutter=0)
        self.assertFalse(result.errors, result.errors)

        class TextCollector(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.svg_depth = 0
                self.text = []

            def handle_starttag(self, tag: str, attrs: list) -> None:
                if tag == "svg":
                    self.svg_depth += 1

            def handle_endtag(self, tag: str) -> None:
                if tag == "svg":
                    self.svg_depth -= 1

            def handle_data(self, data: str) -> None:
                if not self.svg_depth:
                    self.text.append(data)

        collector = TextCollector()
        collector.feed(content)
        text = "".join(collector.text)
        self.assertIn("当一个灵感冒出来，就先把它记下来。", text)
        self.assertIn("把零散信息整理成一条可执行的线索。", text)
        self.assertIn("从一次小小的突破开始，慢慢走到更远的地方。", text)
        self.assertIn("遇到拿不准的说法，先去核实再落笔。", text)

    def test_inline_examples_use_layered_spline_choreography(self) -> None:
        content = (ROOT / "examples/inline-semantic-animation.html").read_text(encoding="utf-8")
        root = ET.fromstring("<root>" + content + "</root>")
        svgs = [node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "svg"]
        self.assertEqual(
            [node.get("data-inline-motion") for node in svgs],
            ["idea", "organize", "breakthrough", "verify"],
        )
        self.assertTrue(all(node.get("height") == "28" for node in svgs))
        self.assertTrue(all(node.get("aria-hidden") == "true" for node in svgs))
        self.assertTrue(all(node.get("viewBox") != "0 0 1 1" for node in svgs))
        self.assertTrue(all(
            max(
                validate_gzh_html.smil_duration_seconds(node.get("dur"))
                for node in svg.iter()
                if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
            ) >= 5.6
            for svg in svgs
        ))

        for svg in svgs:
            animations = [
                node for node in svg.iter()
                if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
            ]
            transforms = [
                node for node in animations
                if node.tag.rsplit("}", 1)[-1] == "animateTransform"
            ]
            self.assertGreaterEqual(len(animations), 16)
            self.assertGreaterEqual(len(transforms), 4)
            self.assertTrue(any(node.get("data-inline-loop-fade") == "true" for node in svg.iter()))
            self.assertTrue(any(node.get("calcMode") == "spline" for node in animations))
            for animation in animations:
                if animation.get("calcMode") != "spline":
                    continue
                values = animation.get("values", "").split(";")
                key_times = animation.get("keyTimes", "").split(";")
                key_splines = animation.get("keySplines", "").split(";")
                self.assertEqual(len(values), len(key_times))
                self.assertEqual(len(values), len(key_splines) + 1)

    def test_confirmed_inline_benchmarks_pass_article_preflight(self) -> None:
        words = (
            "绘本故事", "文件夹", "静帧", "雨夜", "幻想场景", "龙珠", "预览", "微缩世界",
            "图标", "规范", "彩色光标", "播放动画", "准备素材", "收音机", "森林", "日记",
        )
        self.assertEqual({path.stem for path in INLINE_ASSETS.glob("*.svg")}, set(words))
        for word in words:
            self.assertEqual(inline_asset(word), (
                ROOT / "output/inline-svg-demo/svgs" / f"{word}.svg"
            ).read_text(encoding="utf-8").strip())
        mixed = "".join(f'<p><span leaf="">词位</span>{inline_asset(word)}<span leaf="">。</span></p>' for word in words)
        result = validate_gzh_html.validate(article(mixed, editorial=True), ROOT, require_emphasis=True)
        self.assertFalse(result.errors, result.errors)
        self.assertEqual(result.inline_animations, len(words) + 3)
        self.assertEqual(result.body_cjk_chars - validate_gzh_html.validate(article("", editorial=True), ROOT).body_cjk_chars,
                         sum(len(word) + 2 for word in words))

    def test_word_motion_rejects_invalid_geometry_transitions_and_curves(self) -> None:
        source = inline_asset("图标")
        cases = (
            (source.replace('width="33"', 'width="34"', 1), "词盒"),
            (source.replace('fill="currentColor"', 'fill="#374151"', 1), "词字组"),
            (source.replace('values="0;0;1;1;0;0"', 'values="0;0;0;0;0;0"', 1), "插画组"),
            (source.replace(';0.45 0 0.55 1" dur="4.4s"', '" dur="4.4s"', 1), "keySplines 分段数不一致"),
        )
        for broken, message in cases:
            with self.subTest(message=message):
                self.assertNotEqual(broken, source)
                result = validate_gzh_html.validate(article(f"<p>{broken}</p>", editorial=True), ROOT, require_emphasis=True)
                self.assertTrue(any(message in error for error in result.errors), result.errors)
        staggered = re.sub(r'<(animate(?:Transform)?) ', r'<\1 begin="0.8s" ', source)
        result = validate_gzh_html.validate(article(f"<p>{staggered}</p>", editorial=True), ROOT, require_emphasis=True)
        self.assertFalse(result.errors, result.errors)
        self.assertEqual(result.inline_animations, 4)
        broken = staggered.replace('begin="0.8s"', 'begin="0.35s"', 1)
        result = validate_gzh_html.validate(article(f"<p>{broken}</p>", editorial=True), ROOT, require_emphasis=True)
        self.assertTrue(any("同一 begin" in error for error in result.errors))

    def test_historical_motion_lab_is_not_a_production_benchmark(self) -> None:
        content = (ROOT / "examples/inline-motion-lab.html").read_text(encoding="utf-8")
        recipes = (ROOT / "references/inline-motion-recipes.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        result = validate_gzh_html.validate(content, ROOT / "examples", require_emphasis=True)
        self.assertTrue(any("正文行内动画不足" in message for message in result.errors))
        self.assertEqual(result.inline_animations, 0)
        self.assertEqual(result.invalid_inline_animations, 4)
        self.assertGreaterEqual(result.highlights, 3)
        self.assertGreaterEqual(result.secondary_highlights, 3)
        self.assertIn("inline-svg-animation.md", skill)
        self.assertIn("inline-svg-animation.md", recipes)

        svgs = re.findall(r"<svg\b.*?</svg>", content, re.S)
        self.assertEqual(len(svgs), 4)
        expected = ["connect", "compact", "noise", "voice"]
        for source, motion in zip(svgs, expected):
            root = ET.fromstring(source)
            self.assertEqual(root.get("data-inline-motion"), motion)
            self.assertEqual(root.get("height"), "28")
            self.assertIn("#136CFC", source)
            self.assertNotIn("<image", source)
            animations = [
                node for node in root.iter()
                if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
            ]
            self.assertGreaterEqual(len(animations), 16)
            self.assertLessEqual(len(animations), 32)
            durations = [
                validate_gzh_html.smil_duration_seconds(node.get("dur"))
                for node in animations
            ]
            self.assertGreaterEqual(max(durations), 5.6)
            self.assertTrue(all(duration <= 7.2 for duration in durations))
            self.assertGreaterEqual(durations.count(7.2), 8)
            self.assertEqual(source.count('data-inline-loop-fade="true"'), 1)

    def test_inline_motion_assets_are_complete_and_synced(self) -> None:
        expected = {
            "idea", "organize", "breakthrough", "verify", "connect",
            "compact", "noise", "voice", "journey-strip",
        }
        assets = {path.stem: path for path in (ROOT / "assets/inline-motion").glob("*.svg")}
        self.assertEqual(set(assets), expected)
        for name, path in sorted(assets.items()):
            root = ET.parse(path).getroot()
            self.assertEqual(root.get("height"), "28", name)
            self.assertIn("data-inline-motion", root.attrib, name)
            animations = [
                node for node in root.iter()
                if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
            ]
            transforms = [
                node for node in animations
                if node.tag.rsplit("}", 1)[-1] == "animateTransform"
            ]
            opacity = [node for node in animations if node.get("attributeName") == "opacity"]
            self.assertGreaterEqual(len(animations), 16, name)
            self.assertLessEqual(len(animations), 32, name)
            self.assertGreaterEqual(len(transforms), 4, name)
            self.assertGreaterEqual(len(opacity), 8, name)
            self.assertTrue(any(node.get("data-inline-loop-fade") == "true" for node in root.iter()), name)
            self.assertTrue(any(node.get("dur") == "7.2s" for node in animations), name)
            for parent in root.iter():
                parent_tag = parent.tag.rsplit("}", 1)[-1]
                for child in parent:
                    child_tag = child.tag.rsplit("}", 1)[-1]
                    if child_tag == "animate" and child.get("attributeName") in {"height", "width"}:
                        self.assertNotEqual(parent_tag, "path", name)
                    if child_tag not in {"animate", "animateTransform"}:
                        continue
                    values = (child.get("values") or "").split(";") if child.get("values") else []
                    key_times = (child.get("keyTimes") or "").split(";") if child.get("keyTimes") else []
                    key_splines = (child.get("keySplines") or "").split(";") if child.get("keySplines") else []
                    if values and key_times:
                        self.assertEqual(len(values), len(key_times), name)
                    if values and key_splines:
                        self.assertEqual(len(values) - 1, len(key_splines), name)
                    if child.get("calcMode") == "spline":
                        self.assertTrue(key_splines, name)
                        for spline in key_splines:
                            parts = spline.split()
                            self.assertEqual(len(parts), 4, name)
                            [float(part) for part in parts]
        self.assertFalse(sync_inline_motion.sync(check=True))

    def test_process_diagram_generator_builds_vector_modes(self) -> None:
        cases = (
            ("journey", ["选题", "研究", "整理", "排版", "草稿"], "generic"),
            ("track", ["输入", "处理", "校对", "发布"], "generic"),
            ("storyboard", ["收集", "归纳", "成稿"], "documents"),
            ("storyboard", ["测绘", "施工", "验收"], "engineering"),
            ("storyboard", ["迁徙", "寻路", "抵达"], "migration"),
            ("storyboard", ["到银行", "办业务", "领卡"], "bank"),
            ("storyboard", ["配置 API", "发起请求", "获得响应"], "api"),
            ("storyboard", ["输入问题", "模型推理", "生成回答"], "chat"),
            ("storyboard", ["提出问题", "检索资料", "汇总回答"], "rag"),
            ("storyboard", ["设定目标", "调用工具", "整理结果"], "agent"),
            ("storyboard", ["编写代码", "运行测试", "应用交付"], "development"),
            ("storyboard", ["构建产物", "上传云端", "线上监控"], "deployment"),
            ("storyboard", ["触发任务", "执行流程", "完成通知"], "automation"),
            ("storyboard", ["创建画布", "建立组件", "交付原型"], "design"),
        )
        for mode, labels, domain in cases:
            source = create_cat_diagram.build_svg(labels, mode)
            root = ET.fromstring(source)
            self.assertEqual(root.get("data-process-motion"), mode)
            self.assertEqual(root.get("data-process-domain"), domain)
            if mode == "storyboard":
                self.assertEqual(root.get("data-process-template"), "benchmark")
            else:
                self.assertIsNone(root.get("data-process-template"))
            self.assertEqual(root.get("width"), "1000")
            self.assertFalse(any(node.tag.rsplit("}", 1)[-1] == "image" for node in root.iter()))
            self.assertNotIn('<rect width="1000"', source)
            self.assertIn('x="1" y="1" width="998"', source)
            if mode in {"journey", "track"}:
                pointer = next(node for node in root.iter() if node.get("data-process-pointer") == "true")
                self.assertEqual(len(pointer), 1)
                self.assertEqual(pointer[0].tag.rsplit("}", 1)[-1], "path")
                self.assertEqual(pointer[0].get("fill"), "#FFC438")
            else:
                self.assertNotIn('data-process-pointer="true"', source)
            self.assertNotIn("data-process-cat", source)
            animations = [
                node for node in root.iter()
                if node.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform"}
            ]
            self.assertGreaterEqual(len(animations), 3)
            self.assertTrue(any(node.get("dur") == "7.6s" for node in animations))
            font_sizes = [
                int(node.get("font-size"))
                for node in root.iter()
                if node.get("font-size")
            ]
            self.assertLessEqual(max(font_sizes), 34)
            for label in labels:
                self.assertIn(label, source)

        track = ET.fromstring(
            create_cat_diagram.build_svg(["输入", "处理", "校对", "发布"], "track")
        )
        journey = ET.fromstring(
            create_cat_diagram.build_svg(["选题", "研究", "整理", "排版", "草稿"], "journey")
        )
        journey_source = ET.tostring(journey, encoding="unicode")
        self.assertIn('transform="translate(132 225)"', journey_source)
        self.assertIn('transform="translate(868 225)"', journey_source)
        pointer_parents = [
            node for node in track.iter()
            if (node.get("transform") or "").startswith("translate(130 202)")
        ]
        self.assertTrue(pointer_parents)
        self.assertIn('d="M130 148H870"', ET.tostring(track, encoding="unicode"))
        self.assertEqual(
            create_process_motion.build_svg(["输入", "处理", "校对", "发布"], "track"),
            create_cat_diagram.build_svg(["输入", "处理", "校对", "发布"], "track"),
        )

    def test_storyboard_domain_can_be_forced_for_ambiguous_labels(self) -> None:
        source = create_cat_diagram.build_svg(
            ["到达现场", "处理申请", "领取结果"],
            "storyboard",
            "bank",
        )
        root = ET.fromstring(source)
        self.assertEqual(root.get("data-process-domain"), "bank")
        self.assertIn("银行卡", source)
        self.assertIn('x="1" y="1" width="998"', source)
        with self.assertRaisesRegex(ValueError, "无法从阶段词可靠推断"):
            create_process_motion.build_svg(
                ["输入", "处理", "输出"],
                "storyboard",
                "auto",
            )

    def test_process_motion_preflight_scales_and_requires_long_cycle(self) -> None:
        process = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="340" '
            'viewBox="0 0 1000 340" data-process-motion="journey">'
            '<rect width="10" height="10"><animateTransform attributeName="transform" '
            'type="translate" values="0 0;10 0;0 0" dur="7.6s" repeatCount="indefinite"/>'
            '</rect></svg>'
        )
        missing = validate_gzh_html.validate(
            article("", editorial=True), ROOT, require_emphasis=True, require_process_motion=True
        )
        self.assertTrue(any("过程型大图不足" in message for message in missing.errors))
        complete = validate_gzh_html.validate(
            article(process, editorial=True), ROOT, require_emphasis=True, require_process_motion=True
        )
        self.assertFalse(complete.errors, complete.errors)
        self.assertEqual(complete.process_animations, 1)

        short = validate_gzh_html.validate(
            article(process.replace('dur="7.6s"', 'dur="3.8s"'), editorial=True),
            ROOT,
            require_process_motion=True,
        )
        self.assertEqual(short.short_process_animations, 1)
        self.assertTrue(any("过程型 SVG 动画时长不足" in message for message in short.errors))

        benchmark = validate_gzh_html.validate(
            article(
                process.replace(
                    'data-process-motion="journey"',
                    'data-process-motion="journey" data-process-template="benchmark"',
                ),
                editorial=True,
            ),
            ROOT,
            require_emphasis=True,
            require_process_motion=True,
        )
        self.assertEqual(benchmark.benchmark_process_animations, 1)
        self.assertTrue(any("基准样片" in message for message in benchmark.errors))

    def test_full_sample_uses_current_process_motion_asset(self) -> None:
        sample = (ROOT / "examples/dingdang-gzh_示例.html").read_text(encoding="utf-8")
        process_svg = (ROOT / "examples/process-motion-journey.svg").read_text(encoding="utf-8")
        self.assertIn(process_svg, sample)
        with Image.open(ROOT / "examples/process-motion-journey.gif") as fallback:
            self.assertGreater(fallback.n_frames, 40)
            total = 0
            for index in range(fallback.n_frames):
                fallback.seek(index)
                total += fallback.info.get("duration", 0)
            self.assertGreaterEqual(total, 7400)
            self.assertEqual(fallback.info.get("loop"), 0)
        result = validate_gzh_html.validate(
            sample,
            ROOT / "examples",
            gutter=0,
            require_process_motion=True,
        )
        self.assertFalse(result.errors, result.errors)
        self.assertEqual(result.process_animations, 1)

    def test_emphasis_and_motion_preflight_is_mandatory(self) -> None:
        missing = validate_gzh_html.validate(article(""), ROOT, require_emphasis=True)
        self.assertTrue(any("绿色重点短语" in message for message in missing.errors))
        self.assertTrue(any("浅黄次重点" in message for message in missing.errors))
        self.assertTrue(any("正文行内动画" in message for message in missing.errors))
        complete = validate_gzh_html.validate(article("", editorial=True), ROOT, require_emphasis=True)
        self.assertFalse(complete.errors, complete.errors)
        self.assertEqual(complete.highlights, 3)
        self.assertEqual(complete.secondary_highlights, 3)
        self.assertEqual(complete.inline_animations, 3)
        self.assertEqual(complete.static_inline_svgs, 0)

        static_motion = re.sub(r"<animate(?:Transform)?\b[^>]*/>", "", EDITORIAL_REQUIREMENTS)
        partial = validate_gzh_html.validate(article(static_motion), ROOT, require_emphasis=True)
        self.assertTrue(any("正文行内动画" in message for message in partial.errors))
        self.assertEqual(partial.static_inline_svgs, 3)

    def test_inline_animations_require_substantial_cycle(self) -> None:
        short = EDITORIAL_REQUIREMENTS.replace('dur="4.4s"', 'dur="3.8s"')
        result = validate_gzh_html.validate(article(short), ROOT, require_emphasis=True)
        self.assertTrue(any("4.4s 循环" in message for message in result.errors))
        self.assertEqual(result.invalid_inline_animations, 3)
        self.assertEqual(result.inline_animations, 0)

    def test_editorial_minimums_scale_with_article_length(self) -> None:
        self.assertEqual(validate_gzh_html.editorial_minimums(799), (3, 3, 3))
        self.assertEqual(validate_gzh_html.editorial_minimums(800), (4, 4, 4))
        self.assertEqual(validate_gzh_html.editorial_minimums(2000), (4, 4, 4))
        self.assertEqual(validate_gzh_html.editorial_minimums(2001), (6, 6, 5))
        self.assertEqual(validate_gzh_html.editorial_minimums(4000), (6, 6, 5))
        self.assertEqual(validate_gzh_html.editorial_minimums(4001), (8, 8, 6))


class DraftTests(unittest.TestCase):
    def test_readback_detects_lost_word_label_and_outline(self) -> None:
        source = article(f'<p>{inline_asset("日记")}</p>')
        for changed in (source.replace('aria-label="日记"', ''), source.replace('fill="currentColor"', 'fill="#374151"', 1)):
            self.assertTrue(any("原词、词盒或字形路径" in message for message in wechat_draft.compare_readback(source, changed)))

    def test_readback_detects_svg_animation_removal_and_parameter_changes(self) -> None:
        animation = '<animate attributeName="opacity" values="0;1;0" dur="3s" repeatCount="indefinite"/>'
        content = article(f'<svg xmlns="http://www.w3.org/2000/svg"><rect>{animation}</rect></svg>')
        self.assertFalse(wechat_draft.compare_readback(content, content))
        for changed in (content.replace(animation, ""), content.replace('dur="3s"', 'dur="1s"')):
            self.assertTrue(any("SVG 动画" in message for message in wechat_draft.compare_readback(content, changed)))

    def test_only_draft_endpoints_are_permitted(self) -> None:
        with mock.patch.object(wechat_draft.urllib.request, "urlopen") as request:
            with self.assertRaises(ValueError):
                wechat_draft.post_draft("/cgi-bin/freepublish/submit", "secret", {})
            request.assert_not_called()

    def test_default_is_offline_and_create_reads_back_once(self) -> None:
        content = article('<img src="https://mmbiz.qpic.cn/mmbiz_png/a/0">', editorial=True)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article.html"
            path.write_text(content, encoding="utf-8")
            argv = ["wechat_draft.py", "--html", str(path), "--title", "标题", "--thumb-media-id", "cover"]
            with mock.patch.object(sys, "argv", argv), mock.patch.object(wechat_draft, "post_draft") as call, contextlib.redirect_stdout(io.StringIO()):
                wechat_draft.main()
                call.assert_not_called()
            responses = [{"media_id": "draft-id"}, {"news_item": [{"title": "标题", "content": content}]}]
            with mock.patch.object(sys, "argv", argv + ["--create"]), mock.patch.dict(os.environ, {"WECHAT_ACCESS_TOKEN": "secret"}), mock.patch.object(wechat_draft, "post_draft", side_effect=responses) as call, contextlib.redirect_stdout(io.StringIO()):
                wechat_draft.main()
                self.assertEqual([c.args[0] for c in call.call_args_list], ["/cgi-bin/draft/add", "/cgi-bin/draft/get"])

    def test_creation_timeout_is_not_retried(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article.html"
            path.write_text(article("", editorial=True), encoding="utf-8")
            argv = ["wechat_draft.py", "--html", str(path), "--title", "标题", "--thumb-media-id", "cover", "--create"]
            with mock.patch.object(sys, "argv", argv), mock.patch.dict(os.environ, {"WECHAT_ACCESS_TOKEN": "secret"}), mock.patch.object(wechat_draft, "post_draft", side_effect=RuntimeError("超时")) as call, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as error:
                with self.assertRaises(SystemExit):
                    wechat_draft.main()
                self.assertEqual(call.call_count, 1)
                self.assertIn("勿盲目重试", error.getvalue())


if __name__ == "__main__":
    unittest.main()
