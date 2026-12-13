#!/usr/bin/env python3
"""生成放大检查版定制行内动画预览。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "custom-inline-motion"
OUTPUT = ROOT / "examples" / "custom-inline-motion-detail.html"


def main() -> None:
    cards = []
    names = [
        ("custom-prompt-to-timeline", "提示词进入时间线"),
        ("custom-voice-cut", "口播粗剪"),
        ("custom-split-versions", "一份素材做多个版本"),
        ("custom-fill-footage", "生成素材补画面"),
        ("custom-cat-storybook", "两只猫的纸艺绘本"),
        ("custom-source-to-publish", "素材到可发布草稿"),
        ("keyword-storybook", "关键词：绘本故事"),
        ("keyword-folder", "关键词：文件夹"),
        ("keyword-still-frame", "关键词：静帧"),
        ("keyword-rainy-night", "关键词：雨夜"),
        ("keyword-fantasy-scene", "关键词：幻想场景"),
        ("keyword-dragon-ball", "关键词：龙珠"),
        ("keyword-preview", "关键词：预览"),
        ("keyword-miniature-world", "关键词：微缩世界"),
    ]
    for name, title in names:
        source = (ASSETS / f"{name}.svg").read_text(encoding="utf-8")
        cards.append(
            f'<article><h2>{title}</h2><div class="stage">{source}</div>'
            '<p>参考风格迁移版，保留多层物件、密集关键帧、局部状态和物件结果；不默认追加绿色对号或确认徽章。</p></article>'
        )
    html = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>高密度定制行内动画</title><style>'
        '*{box-sizing:border-box}body{margin:0;background:#edf4f7;color:#152641;'
        'font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}'
        'main{width:min(100%,760px);margin:0 auto;padding:24px 16px 48px}'
        'h1{font-size:26px;margin:0 0 8px}header{color:#66788a;margin-bottom:20px}'
        'article{background:#fff;border:1px solid #dce6ef;border-radius:12px;padding:18px;margin:0 0 16px}'
        'h2{font-size:18px;margin:0 0 12px}.stage{min-height:150px;display:flex;align-items:center;justify-content:center;background:#f8fafc;border-radius:8px;overflow:visible}'
        '.stage svg{width:auto!important;height:140px!important;overflow:visible!important}.stage svg[data-inline-loop-fade]{width:auto!important}'
        'p{margin:12px 0 0;color:#66788a;font-size:13px}@media(max-width:480px){main{padding:16px 10px}.stage{min-height:130px}.stage svg{height:115px!important}}'
        '</style></head><body><main><h1>高密度定制行内动画</h1><header>同一套参考实现，放大检查物件层、动作层、状态色和循环节奏。</header>'
        + ''.join(cards)
        + '</main></body></html>'
    )
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"预览：{OUTPUT}")


if __name__ == "__main__":
    main()
