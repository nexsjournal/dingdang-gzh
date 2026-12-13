#!/usr/bin/env python3
"""生成参考 SVG 与定制案例的本地手机流预览。"""

from __future__ import annotations

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "assets" / "reference-inline-motion"
CUSTOM = ROOT / "assets" / "custom-inline-motion"
OUTPUT = ROOT / "examples" / "reference-inline-motion.html"


def embed(path: Path, attribute: str) -> str:
    source = path.read_text(encoding="utf-8").strip()
    updated = source.replace(
        "role=\"img\"",
        f"role=\"img\" aria-hidden=\"true\" {attribute}=\"{path.stem}\"",
        1,
    )
    if updated == source:
        updated = re.sub(
            r"<svg\b",
            f'<svg aria-hidden="true" {attribute}="{path.stem}"',
            updated,
            count=1,
        )
    return updated


def main() -> None:
    reference_items = [
        ("reference-01-seedance-title", "标题层和结果物件", "这枚标题动画先显示“撼动 Seedance 2.5”，再让结果物件进入。"),
        ("reference-02-editing-cards-a", "卡片翻开 A", "把插件、素材或任务卡片放在一句话后。"),
        ("reference-03-editing-cards-b", "卡片翻开 B", "同一视觉物件可以按另一段上下文换节奏。"),
        ("reference-04-camera-track", "摄像机沿轨道", "解释运镜、推轨或镜头方向。"),
        ("reference-05-open-source-machine", "设备与开源", "解释工具、运行环境和状态灯。"),
        ("reference-06-gift-box", "礼盒交付", "解释发布、赠送和完成结果。"),
        ("reference-07-jianying", "剪映粗剪", "解释剪辑、胶片和时间线。"),
        ("reference-08-repeat-cut", "重复剪辑", "解释多遍尝试、版本切换和重复片段。"),
        ("reference-09-fill-footage", "补画面", "解释生成素材补入空白位置。"),
    ]
    custom_items = [
        ("custom-prompt-to-timeline", "提示词进入时间线", "把文案和素材交给 Agent。"),
        ("custom-voice-cut", "口播粗剪", "声波进入剪辑框，字幕线逐行生成。"),
        ("custom-split-versions", "一份素材做多版", "同一条素材继续做多个版本。"),
        ("custom-fill-footage", "生成素材补画面", "缺画面时调用模型补一段。"),
        ("custom-cat-storybook", "两只猫的纸艺绘本", "把两只猫的故事做成绘本。"),
        ("custom-source-to-publish", "素材到可发布草稿", "本地素材经过预览后进入发布状态。"),
        ("keyword-storybook", "关键词：绘本故事", "纸页翻开，故事场景逐层站起来。"),
        ("keyword-folder", "关键词：文件夹", "文件夹打开，素材卡片逐层整理。"),
        ("keyword-still-frame", "关键词：静帧", "画面定格，快门与取景框完成锁定。"),
        ("keyword-rainy-night", "关键词：雨夜", "雨线、窗光和水面倒影形成夜景。"),
        ("keyword-fantasy-scene", "关键词：幻想场景", "拱门打开，幻想空间和星点进入。"),
        ("keyword-dragon-ball", "关键词：龙珠", "中心光球旋转，七颗星点围绕聚拢。"),
        ("keyword-preview", "关键词：预览", "播放窗口扫描画面，时间线推进到确认。"),
        ("keyword-miniature-world", "关键词：微缩世界", "小屋、道路和灯光在盒中逐一亮起。"),
    ]
    parts = [
        "<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>参考 SVG 与定制案例</title>",
        "<style>*{box-sizing:border-box}body{margin:0;background:#edf4f7;color:#374151;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;font-size:15px;line-height:1.9}.toolbar{padding:14px 18px;background:#fff;border-bottom:1px solid #dce9f5;position:sticky;top:0;z-index:2}.toolbar strong{color:#136cfc}.stage{width:min(100%,720px);margin:18px auto;padding:0 14px}.card{background:#fff;border:1px solid #dce6ef;border-radius:12px;padding:16px 16px 20px;margin:0 0 14px}.card h2{margin:0 0 8px;color:#152641;font-size:17px;line-height:1.4}.card p{margin:0 0 8px}.motion-line{font-size:16px;line-height:2.2}.motion-line svg{margin:0 3px;vertical-align:-5px;overflow:visible}.reference-tag{font-size:11px;color:#66788a}.custom .card{border-color:#bcd2f4}.custom .card h2{color:#136cfc}@media(max-width:480px){.stage{padding:0 10px}.card{padding:13px 12px}.motion-line{font-size:15px}}</style></head><body>",
        "<header class=\"toolbar\"><strong>dingdang-gzh</strong> · 参考 SVG 复刻与定制案例</header><main class=\"stage\"><div class=\"card\"><p>参考文章的原始 SVG 保存在 assets/reference-inline-motion/，下面保留原有 4.4–6 秒节奏和密集关键帧。定制案例统一按你的公众号生产规范重绘为 28px / 7.2s。</p></div>",
        "<h1 style=\"font-size:24px;color:#152641;margin:22px 0 12px\">参考文章复刻</h1>",
    ]
    for name, title, description in reference_items:
        parts.append(
            f'<article class="card"><h2>{title}</h2><p class="reference-tag">{description}</p><p class="motion-line">我们把这枚动画放在句子中间 {embed(REFERENCE / (name + ".svg"), "data-reference-inline-motion")} ，继续往下读。</p></article>'
        )
    parts.append('<section class="custom"><h1 style="font-size:24px;color:#152641;margin:26px 0 12px">适合公众号文章的定制案例</h1>')
    for name, title, description in custom_items:
        parts.append(
            f'<article class="card"><h2>{title}</h2><p class="reference-tag">{description}</p><p class="motion-line">这句文案后面放 {embed(CUSTOM / (name + ".svg"), "data-custom-inline-motion")} ，动画服务于这一个动作。</p></article>'
        )
    parts.append("</section></main></body></html>")
    OUTPUT.write_text("".join(parts), encoding="utf-8")
    print(f"预览：{OUTPUT}")


if __name__ == "__main__":
    main()
