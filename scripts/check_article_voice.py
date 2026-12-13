#!/usr/bin/env python3
"""检查 article.md 的两代 AI 模板、客服免责腔、句长节奏和作者声线信号。

这是改写辅助工具，不替代朗读、事实核对和人工判断。
"""

from __future__ import annotations

import argparse
import math
import re
import statistics
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

CJK = re.compile(r"[\u3400-\u9fff]")
TOKEN = re.compile(r"[\u3400-\u9fff]|[A-Za-z0-9]+")
RULES = (
    (
        "不是A，而是B",
        re.compile(
            r"(?:这(?:并)?不是(?:一次|一种|简单|单纯|普通|传统|仅仅)|并非(?:一次|一种|简单|单纯)|"
            r"不是(?:一次|一种|简单的|单纯的))[^。！？!?\n]{1,38}[，,]\s*(?:而是|是)[^。！？!?\n]{1,50}"
            r"|这(?:并)?不是[^。！？!?\n]{1,30}[，,]\s*(?:而是|是)[^。！？!?\n]{1,40}"
            r"(?:重构|重塑|革命|升级|意义|本质|逻辑|终点|起点|全部)"
        ),
        "删掉抽象对举升华骨架，直接写具体对象、动作或判断；具象动作对比不误改。",
        "high",
    ),
    (
        "不仅A，而且B",
        re.compile(r"不仅[^。！？!?\n]{1,40}[，,]?\s*(?:而且|更是)"),
        "拆成两件具体事实；不要为了强调而对称排比。",
        "high",
    ),
    (
        "不是A，也不是B，更像C",
        re.compile(r"不是[^。！？!?\n]{1,30}[，,]\s*也不是[^。！？!?\n]{1,30}[，,]\s*(?:更像|而是)"),
        "先删一次否定，直接给C或实际画面。",
        "high",
    ),
    (
        "与其说A，不如说B",
        re.compile(r"与其说[^。！？!?\n]{0,40}不如说"),
        "直接写判断，别用对仗句制造深度。",
        "high",
    ),
    (
        "这不仅是A，更是B",
        re.compile(r"这不仅是[^。！？!?\n]{0,40}(?:更是|也是)"),
        "把两端分别写成具体事实，不做升华式并列。",
        "high",
    ),
    (
        "真正A的是B",
        re.compile(r"真正[^。！？!?\n]{1,25}(?:的是|，?是)"),
        "改成能落地的判断或动作。",
        "high",
    ),
    (
        "在这个……时代",
        re.compile(r"在这个[^。！？!?\n]{0,20}时代"),
        "从具体时间、场景或一次经历起笔。",
        "high",
    ),
    (
        "值得注意的是",
        re.compile(r"值得注意(?:的是)?"),
        "直接说要注意什么，省掉报告式提示词。",
        "high",
    ),
    (
        "从某种意义上说",
        re.compile(r"从某种意义上"),
        "直接给判断或限定条件。",
        "high",
    ),
    (
        "这意味着",
        re.compile(r"这意味着"),
        "把“意味着”后面的结论直接写出来。",
        "medium",
    ),
    (
        "随着……",
        re.compile(r"随着[^。！？!?\n]{0,45}[，,。！？!?]"),
        "换成具体主体和变化。",
        "medium",
    ),
    (
        "总的来说/综上",
        re.compile(r"总的来说|总而言之|综上"),
        "用作者自己的大白话判断收束。",
        "medium",
    ),
    (
        "让我们……",
        re.compile(r"让我们(?:一起)?"),
        "改成第一人称实际操作或邀请。",
        "medium",
    ),
    (
        "你有没有发现",
        re.compile(r"你有没有(?:发现|想过|注意到)"),
        "直接写场景，不要先向读者提问。",
        "medium",
    ),
    (
        "在……的今天",
        re.compile(r"在[^。！？!?\n]{0,18}的今天"),
        "用具体事件或时间替代泛化背景。",
        "medium",
    ),
    (
        "一方面……另一方面",
        re.compile(r"一方面[^。！？!?\n]{0,45}另一方面"),
        "分开写两块具体内容，少用对称连接。",
        "medium",
    ),
)
REPORT_RULES = (
    (
        "本文将/文章将从",
        re.compile(r"(?:本文|这篇文章)(?:将|会|主要|从)"),
        "删掉报告式预告，直接进入具体问题或场景。",
        "high",
    ),
    (
        "具体来说/具体而言",
        re.compile(r"具体(?:来说|而言)"),
        "能直接说的事就直接说，少用论文式展开词。",
        "medium",
    ),
    (
        "我们可以看到/由此可见",
        re.compile(r"不难看出|由此可见"),
        "换成作者自己的观察，或把证据直接摆出来。",
        "medium",
    ),
    (
        "总结一下/最后总结",
        re.compile(r"总结一下|最后总结|小结一下"),
        "删掉总结动作，改成一个判断、限制或下一步。",
        "medium",
    ),
    (
        "下面来看看/下面介绍",
        re.compile(r"下面(?:我们)?(?:来)?(?:看看|聊聊|介绍|分析)"),
        "直接开始讲对象或动作，不用先报幕。",
        "medium",
    ),
    (
        "主要有N点",
        re.compile(r"(?:主要|核心|关键)有[一二三四五六七八九十\d]+(?:点|个|条)"),
        "先把最重要的一点说透，再决定是否列其余几点。",
        "medium",
    ),
    (
        "这篇文章想说明",
        re.compile(r"这篇文章(?:想|要)(?:说明|讲|讨论)"),
        "直接写文章要回答的那个具体问题。",
        "medium",
    ),
)
DISCLAIMER_RULES = (
    (
        "大致体感/没严格计时",
        re.compile(r"(?:只是|仅为)(?:大致|个人)?体感|没有严格计时"),
        "真要交代没掐表，用一句大白话带过一次就行，别反复补免责。",
        "medium",
    ),
    (
        "受环境/任务因素影响",
        re.compile(r"(?:会)?受(?:到)?[^。！？!?\n]{0,16}(?:因素)?影响|因[^。！？!?\n]{0,12}而(?:异|不同)"),
        "删掉法务式免责补丁。",
        "medium",
    ),
    (
        "不能当成每次/具体还要看",
        re.compile(r"不能当成每次|具体(?:耗时|速度|效果)[^。！？!?\n]{0,16}(?:差异|变化|观察|看)"),
        "不要每节末尾都给自己打预防针。",
        "medium",
    ),
    (
        "建议逐张/先用自己的试试",
        re.compile(r"(?:建议|还是)(?:要)?(?:逐张|逐句)(?:检查|看一下|确认)|先用自己的[^。！？!?\n]{0,10}试试"),
        "把提醒合并进一处实操动作，不要像客服模板一样复读。",
        "medium",
    ),
    (
        "以官方最新为准",
        re.compile(r"以官方(?:最新|当前)?[^。！？!?\n]{0,8}为准"),
        "少用说明书免责腔。",
        "medium",
    ),
)
GEN2_RULES = (
    (
        "鸡汤尾·说不定它也会",
        re.compile(r"说不定[，,]?它也会|成为你会一直用下去"),
        "删掉温柔鸡汤尾，换成真实使用感受或实操建议。",
        "high",
    ),
    (
        "文艺腔·藏在这个问题里",
        re.compile(r"(?:就)?藏在这个问题里"),
        "改成直白的大白话判断。",
        "high",
    ),
    (
        "文艺腔·翻到安静/第一页",
        re.compile(r"翻到了一页安静|故事没有特别大的结尾|从你的第一页开始|翻过下一页[，,]?你会看见"),
        "删掉散文式抒情滤镜，用作者平时的口气收尾。",
        "high",
    ),
    (
        "文艺腔·低得有点不真实",
        re.compile(r"低得有点不真实"),
        "用具体的耗时/花费数字替代“低得有点不真实”这类常见 AI 感叹。",
        "high",
    ),
    (
        "抒情升华·也许这就是",
        re.compile(r"(?:这|也许|或许)(?:也许|或许)?就是[^。！？!?\n]{0,20}(?:意义|魅力|原因|价值)"),
        "删掉空泛升华，直接说具体事实。",
        "high",
    ),
    (
        "叙事套话·心里一动",
        re.compile(r"(?:于是|当时)?心里一动"),
        "改成大白话“我就想…… / 刚好想着……”，别写书面叙事套话。",
        "high",
    ),
    (
        "翻译腔·很私人的原因",
        re.compile(r"很私人的(?:原因|需求|理由)"),
        "改成“比较偏向我个人的场景”或“有意思的点”。",
        "high",
    ),
    (
        "装活人套话·不务正业/甩回去改",
        re.compile(r"(?:本来|有点)算[“「]?不务正业|当测试兼产品经理|甩回去让它改"),
        "别演“活人博主”，直接平实讲真实体验和为什么要这么改。",
        "high",
    ),
    (
        "戏剧化动词·落进/送上商店",
        re.compile(r"自动落进|送上了商店"),
        "换成正常平实说法（如“自动记录进去”“顺手把上架也搞定了”）。",
        "high",
    ),
)
CONCRETE_OPENING = re.compile(
    r"\d|\.(?:png|jpe?g|gif|mp4|mov|md|html|py|json)\b|https?://|"
    r"[「『“]|按钮|页面|窗口|界面|后台|终端|输入框|弹窗|报错|文件|"
    r"文件夹|表格|聊天记录|邮件|提示词|代码|仓库|订单|账单|链接|"
    r"截图|场景|画面|视频|镜头|网站|产品|应用|项目|资料|测试|模型|账号|"
    r"设置|菜单|入口|版本|路径|Token|额度|羊毛",
    re.I,
)
ACTION_OPENING = re.compile(
    r"(?:看到|刷到|点开|打开|跑了|试了|做了|做好了|接了|装上|改了|问了|"
    r"测了|发现|卡在|花了|拿到|收到|上传|导出|生成|提交|复制|删掉|发给|"
    r"丢给|白嫖|领到|领了|搓了|开始(?:试|做|用|跑)|准备(?:试|做|用|跑|接)|"
    r"想试|先看|先给|把)"
)
SPOKEN_MARKERS = (
    "说实话", "好嘛", "哎嘿", "反正", "居然", "其实", "有点",
    "你看", "结果发现", "我一开始", "少啰嗦", "这不", "嘛",
    "白嫖", "折腾", "顺手", "索性", "直呼", "上瘾", "说白了",
    "有一说一", "挺不错", "挺爽", "挺值", "挺好", "真就",
)


@dataclass
class TemplateHit:
    label: str
    count: int
    advice: str
    severity: str


@dataclass
class VoiceReport:
    chars: int = 0
    sentences: int = 0
    paragraphs: int = 0
    headings: int = 0
    mean_sentence: float = 0.0
    sentence_cv: float = 0.0
    short_ratio: float = 0.0
    long_ratio: float = 0.0
    max_same_band: int = 0
    paragraph_cv: float = 0.0
    trigram_entropy: float = 0.0
    first_person_per_1000: float = 0.0
    reader_per_1000: float = 0.0
    spoken_markers: int = 0
    opening_specific: bool = True
    opening_action: bool = True
    carriers: list[str] = field(default_factory=list)
    section_lengths: list[int] = field(default_factory=list)
    section_cv: float = 0.0
    template_hits: list[TemplateHit] = field(default_factory=list)
    report_hits: list[TemplateHit] = field(default_factory=list)
    disclaimer_hits: list[TemplateHit] = field(default_factory=list)
    gen2_hits: list[TemplateHit] = field(default_factory=list)
    poseur_short_paragraphs: int = 0
    warnings: list[str] = field(default_factory=list)


def markdown_to_prose(text: str) -> tuple[str, int]:
    """去掉 Markdown 结构，保留正文；返回正文和标题数量。"""
    text = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, count=1, flags=re.S)
    headings = len(re.findall(r"^\s{0,3}#{1,6}\s+", text, flags=re.M))
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"!\[\[[^\]]*\]\]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[\[swap:[^|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[(?:IMAGE|PROCESS):[^\]]*\]\]", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("==", "").replace("^^", "")
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.M)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.M)
    text = re.sub(r"^\s*\d+[.)、]\s*", "", text, flags=re.M)
    text = re.sub(r"^\s*(?:---+|\*\*\*+)\s*$", "", text, flags=re.M)
    text = re.sub(r"^\s*\|.*\|\s*$", "", text, flags=re.M)
    return text, headings


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"[ \t\r\n]+", "", text)
    chunks = re.split(r"(?<=[。！？!?])", text)
    return [
        chunk.strip("，,、；;：:“”\"'（）()【】[]… ")
        for chunk in chunks
        if CJK.search(chunk)
    ]


def presentation_carriers(text: str) -> list[str]:
    """识别 Markdown 中实际存在的呈现载体，不把章节标题算作载体。"""
    carriers: list[str] = []
    checks = (
        ("图片/视频", r"!\[[^\]]*\]\([^)]*\)|<video\b|\[\[IMAGE:", re.I),
        ("表格", r"^\s*\|.+\|\s*$", re.M),
        ("列表", r"^\s*[-*+]\s+", re.M),
        ("编号步骤", r"^\s*\d+[.)、]\s+", re.M),
        ("引用/对话", r"^\s*>\s?", re.M),
        ("代码/提示词", r"```", re.M),
        ("过程图", r"\[\[PROCESS:", re.I),
    )
    for label, pattern, flags in checks:
        if re.search(pattern, text, flags):
            carriers.append(label)
    return carriers


def markdown_section_lengths(text: str) -> list[int]:
    """按二级标题切分正文，统计每节汉字数；标题本身不计。"""
    sections: list[int] = []
    current: list[str] = []
    in_section = False
    for line in text.splitlines():
        if re.match(r"^\s{0,3}##\s+", line):
            if in_section:
                length = len(CJK.findall("\n".join(current)))
                if length:
                    sections.append(length)
            current = []
            in_section = True
        elif in_section:
            current.append(line)
    if in_section:
        length = len(CJK.findall("\n".join(current)))
        if length:
            sections.append(length)
    return sections


def token_length(text: str) -> int:
    return len(TOKEN.findall(text))


def trigram_entropy(text: str) -> float:
    chars = CJK.findall(text)
    if len(chars) < 3:
        return 0.0
    grams = Counter("".join(chars[index:index + 3]) for index in range(len(chars) - 2))
    total = sum(grams.values())
    return -sum(count / total * math.log2(count / total) for count in grams.values())


def analyze_text(text: str) -> VoiceReport:
    carriers = presentation_carriers(text)
    section_lengths = markdown_section_lengths(text)
    prose, headings = markdown_to_prose(text)
    paragraphs = [
        re.sub(r"\s+", "", block)
        for block in re.split(r"\n\s*\n", prose)
        if CJK.search(block)
    ]
    sentences = split_sentences(prose)
    lengths = [token_length(sentence) for sentence in sentences]
    chars = len(CJK.findall(prose))
    report = VoiceReport(
        chars=chars,
        sentences=len(sentences),
        paragraphs=len(paragraphs),
        headings=headings,
        trigram_entropy=trigram_entropy(prose),
        carriers=carriers,
        section_lengths=section_lengths,
    )
    if not lengths:
        report.warnings.append("正文没有识别到可分析的中文句子。")
        return report

    report.mean_sentence = statistics.mean(lengths)
    report.sentence_cv = statistics.pstdev(lengths) / report.mean_sentence
    report.short_ratio = sum(length <= 12 for length in lengths) / len(lengths)
    report.long_ratio = sum(length >= 35 for length in lengths) / len(lengths)
    bands = ["S" if length <= 12 else "M" if length <= 30 else "L" for length in lengths]
    longest_run = current_run = 1
    longest_m_run = current_m_run = 1 if bands[0] == "M" else 0
    for previous, current in zip(bands, bands[1:]):
        current_run = current_run + 1 if previous == current else 1
        longest_run = max(longest_run, current_run)
        if current == "M":
            current_m_run = current_m_run + 1 if previous == "M" else 1
            longest_m_run = max(longest_m_run, current_m_run)
        else:
            current_m_run = 0
    report.max_same_band = longest_run

    paragraph_lengths = [token_length(paragraph) for paragraph in paragraphs]
    if paragraph_lengths and statistics.mean(paragraph_lengths):
        report.paragraph_cv = (
            statistics.pstdev(paragraph_lengths) / statistics.mean(paragraph_lengths)
        )
    if len(section_lengths) >= 2 and statistics.mean(section_lengths):
        report.section_cv = (
            statistics.pstdev(section_lengths) / statistics.mean(section_lengths)
        )

    report.poseur_short_paragraphs = sum(
        1 for paragraph in paragraphs if 1 <= token_length(paragraph) <= 5
    )

    first_person = len(re.findall(r"我|我们", prose))
    reader = len(re.findall(r"你|大家|咱们", prose))
    if chars:
        report.first_person_per_1000 = first_person / chars * 1000
        report.reader_per_1000 = reader / chars * 1000
    report.spoken_markers = sum(prose.count(marker) for marker in SPOKEN_MARKERS)
    opening_text = re.sub(r"^\s*#\s+.*$", "", text, count=1, flags=re.M)
    opening_prose, _ = markdown_to_prose(opening_text)
    opening = re.sub(r"\s+", "", opening_prose)[:300]
    report.opening_specific = bool(CONCRETE_OPENING.search(opening))
    report.opening_action = bool(ACTION_OPENING.search(opening))

    for label, pattern, advice, severity in RULES:
        count = len(pattern.findall(prose))
        if count:
            report.template_hits.append(TemplateHit(label, count, advice, severity))
    if (
        re.search(r"首先", prose)
        and re.search(r"其次", prose)
        and re.search(r"(?:最后|最终)", prose)
    ):
        report.template_hits.append(
            TemplateHit(
                "首先/其次/最后",
                1,
                "按动作或问题组织段落，不要用序号词自动串全文。",
                "high",
            )
        )
    for label, pattern, advice, severity in REPORT_RULES:
        count = len(pattern.findall(prose))
        if count:
            report.report_hits.append(TemplateHit(label, count, advice, severity))
    for label, pattern, advice, severity in DISCLAIMER_RULES:
        count = len(pattern.findall(prose))
        if count:
            report.disclaimer_hits.append(TemplateHit(label, count, advice, severity))
    for label, pattern, advice, severity in GEN2_RULES:
        count = len(pattern.findall(prose))
        if count:
            report.gen2_hits.append(TemplateHit(label, count, advice, severity))

    high_hits = [hit for hit in report.template_hits if hit.severity == "high"]
    if high_hits:
        report.warnings.append(
            "出现高优先级第一代 AI 模板："
            + "、".join(f"{hit.label}×{hit.count}" for hit in high_hits)
        )
    if len(report.template_hits) >= 3:
        report.warnings.append("第一代模板句类型偏多，读起来容易像通用分析稿。")
    high_report_hits = [hit for hit in report.report_hits if hit.severity == "high"]
    if high_report_hits:
        report.warnings.append(
            "出现报告式预告："
            + "、".join(f"{hit.label}×{hit.count}" for hit in high_report_hits)
        )
    if len(report.report_hits) >= 2:
        report.warnings.append("报告式套话偏多，改为直接给观察、动作或判断。")

    disclaimer_total = sum(hit.count for hit in report.disclaimer_hits)
    if disclaimer_total >= 2:
        report.warnings.append(
            f"出现客服/法务式免责补丁（{disclaimer_total} 处）："
            + "、".join(f"{hit.label}×{hit.count}" for hit in report.disclaimer_hits)
            + "；真人分享不用每段找补。"
        )
    if report.gen2_hits:
        report.warnings.append(
            "出现第二代 AI 味（清冷文艺/温柔鸡汤句式）："
            + "、".join(f"{hit.label}×{hit.count}" for hit in report.gen2_hits)
        )
    if report.poseur_short_paragraphs >= 4:
        report.warnings.append(
            f"出现 {report.poseur_short_paragraphs} 处 ≤5 字极简独段，留意是否在刻意切碎句子装酷。"
        )

    if len(lengths) >= 20 and report.sentence_cv < 0.42:
        report.warnings.append("句长过于均匀，缺少天然起伏；适当保留长口语复合句与真情绪短句。")
    if len(lengths) >= 20 and report.short_ratio < 0.08 and report.long_ratio < 0.12:
        report.warnings.append("短句和长句都偏少，句子容易挤在中间长度。")
    if longest_m_run >= 8 and report.sentence_cv < 0.45:
        report.warnings.append(f"连续 {longest_m_run} 句处于中等长度区间，节奏过于平。")
    if report.paragraphs >= 8 and report.paragraph_cv < 0.35:
        report.warnings.append("段落长度过于整齐，缺少偏心展开与关键句停顿。")
    opening_counter = Counter(
        re.sub(r"\s+", "", paragraph)[:3]
        for paragraph in paragraphs
        if len(re.sub(r"\s+", "", paragraph)) >= 16
    )
    if opening_counter and report.paragraphs >= 10:
        common_opening, count = opening_counter.most_common(1)[0]
        if count >= 4 and count / report.paragraphs >= 0.3:
            report.warnings.append(
                f"有 {count} 个段落都用「{common_opening}」开头，段落入口过于单一。"
            )
    if chars >= 500 and not report.opening_specific and not report.opening_action:
        report.warnings.append(
            "开头 300 字缺少具体对象和作者动作，先给现场、结果或操作。"
        )
    elif chars >= 500 and not report.opening_specific:
        report.warnings.append(
            "开头 300 字缺少可指认的对象，补截图、页面、数字、文件名或原话。"
        )
    elif chars >= 500 and not report.opening_action:
        report.warnings.append(
            "开头 300 字缺少作者动作，补一个「我看了/试了/改了/卡在」的动作链。"
        )
    if len(section_lengths) >= 4 and report.section_cv < 0.22:
        report.warnings.append(
            "各章节长度过于整齐（端水），找出最爽/最翻车的一节展开，其余压缩。"
        )
    if chars >= 500 and first_person + reader == 0:
        report.warnings.append("缺少第一人称或读者称呼，作者声线信号偏弱。")
    if chars >= 800 and report.spoken_markers == 0:
        report.warnings.append(
            "全文口语标记为 0，读起来偏冷冰冰的说明书，请对照真人语料加回口语转折或个人情绪。"
        )
    return report


def format_report(report: VoiceReport) -> str:
    lines = [
        f"声线检查：{report.chars} 个正文汉字，{report.sentences} 句，"
        f"{report.paragraphs} 段，{report.headings} 个标题",
        f"句长：均值 {report.mean_sentence:.1f}，CV {report.sentence_cv:.2f}，"
        f"短句 {report.short_ratio:.0%}，长句 {report.long_ratio:.0%}，"
        f"同节奏最长连跑 {report.max_same_band} 句",
        f"段落长度 CV：{report.paragraph_cv:.2f}（≤5 字极简独段 {report.poseur_short_paragraphs} 处）",
        f"章节长度 CV：{report.section_cv:.2f}（{len(report.section_lengths)} 个二级章节）",
        f"用字复杂度辅助值（trigram 熵，不等同模型 perplexity）：{report.trigram_entropy:.2f}",
        f"声线信号：我/我们 {report.first_person_per_1000:.1f}/千字，"
        f"你/大家/咱们 {report.reader_per_1000:.1f}/千字，口语标记 {report.spoken_markers} 处",
        f"开头具体性：具体对象 {'有' if report.opening_specific else '无'}，"
        f"作者动作 {'有' if report.opening_action else '无'}",
        f"呈现载体：{'、'.join(report.carriers) if report.carriers else '无'}",
    ]
    if report.template_hits:
        lines.append("第一代 AI 模板命中：")
        for hit in report.template_hits:
            lines.append(f"- [{hit.severity}] {hit.label} ×{hit.count}：{hit.advice}")
    else:
        lines.append("第一代 AI 模板命中：无。")
    if report.disclaimer_hits:
        lines.append("客服/法务免责腔命中：")
        for hit in report.disclaimer_hits:
            lines.append(f"- [{hit.severity}] {hit.label} ×{hit.count}：{hit.advice}")
    else:
        lines.append("客服/法务免责腔命中：无。")
    if report.gen2_hits:
        lines.append("第二代 AI 味（文艺/鸡汤腔）命中：")
        for hit in report.gen2_hits:
            lines.append(f"- [{hit.severity}] {hit.label} ×{hit.count}：{hit.advice}")
    else:
        lines.append("第二代 AI 味（文艺/鸡汤腔）命中：无。")
    if report.report_hits:
        lines.append("报告式表达命中：")
        for hit in report.report_hits:
            lines.append(f"- [{hit.severity}] {hit.label} ×{hit.count}：{hit.advice}")
    else:
        lines.append("报告式表达命中：无。")
    if report.warnings:
        lines.append("需要处理：")
        lines.extend(f"- {warning}" for warning in report.warnings)
    else:
        lines.append("自动检查未发现明显问题。")
    lines.extend(
        [
            "人工朗读检查：",
            "- 开头是否直接进了现场，而不是先铺行业背景。",
            "- 中段有没有偏心（好玩的展开、一般的带过），而不是每节平均用力。",
            "- 有没有保留真实卡壳/吐槽/算账，且不硬插重复表格。",
            "- 结尾是否自然收工，没有鸡汤升华、客服找补或强行回扣开头物件。",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path)
    parser.add_argument("--strict", action="store_true", help="有警告时返回非零状态")
    args = parser.parse_args()
    try:
        text = args.article.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(str(exc))
    report = analyze_text(text)
    print(format_report(report))
    if args.strict and report.warnings:
        raise SystemExit(1)
    if not report.sentences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
