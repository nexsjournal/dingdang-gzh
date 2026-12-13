#!/usr/bin/env python3
"""生成八枚蓝色关键词行内动画的独立放大预览。"""

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "custom-inline-motion"
OUTPUT = ROOT / "examples" / "blue-keyword-motion.html"

ITEMS = [
    ("keyword-storybook", "绘本故事", "纸页打开，城堡、树屋和星点逐层站起来。"),
    ("keyword-folder", "文件夹", "文件夹打开，三层素材卡滑出并整理到轨道。"),
    ("keyword-still-frame", "静帧", "取景框锁定，快门转动后画面停在一帧。"),
    ("keyword-rainy-night", "雨夜", "雨线落下，窗光、屋顶和水面倒影依次出现。"),
    ("keyword-fantasy-scene", "幻想场景", "拱门打开，浮岛、星点和中心光源组成幻想场景。"),
    ("keyword-dragon-ball", "龙珠", "中心光球旋转，七颗星点沿轨道聚拢。"),
    ("keyword-preview", "预览", "播放窗口扫描画面，时间线推进到完成。"),
    ("keyword-miniature-world", "微缩世界", "小屋、道路和灯光在盒中逐一亮起。"),
]


def main() -> None:
    cards = []
    for name, title, description in ITEMS:
        source = (ASSETS / f"{name}.svg").read_text(encoding="utf-8")
        cards.append(
            f'<article><h2>{title}</h2><p>{description}</p><div class="stage">{source}</div>'
            '<small>28px 行内画布 · 7.2s 主循环 · 蓝色物件分镜</small></article>'
        )
    html = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>蓝色关键词行内动画</title><style>'
        '*{box-sizing:border-box}body{margin:0;background:#edf4f7;color:#102a43;'
        'font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}'
        'main{width:min(100%,760px);margin:0 auto;padding:24px 16px 48px}'
        'h1{margin:0 0 8px;font-size:26px}header{margin:0 0 20px;color:#5f7288;line-height:1.8}'
        'article{margin:0 0 16px;padding:18px;border:1px solid #cbdff1;border-radius:12px;background:#fff}'
        'h2{margin:0 0 4px;font-size:18px;color:#164e8c}p{margin:0 0 12px;color:#45627d;line-height:1.8}'
        '.stage{min-height:140px;display:flex;align-items:center;justify-content:center;overflow:visible;background:#f8fbff;border-radius:8px}'
        '.stage svg{width:auto!important;height:140px!important;overflow:visible!important}'
        'small{display:block;margin-top:10px;color:#7a91a7}@media(max-width:480px){main{padding:16px 10px}.stage{min-height:120px}.stage svg{height:112px!important}}'
        '</style></head><body><main><h1>蓝色关键词行内动画</h1>'
        '<header>这八枚动画以参考文章的层级、错峰关键帧和局部姿态为制作基准。每枚动画都用物件状态变化收束结果，不默认追加绿色对号或确认徽章。</header>'
        + "".join(cards)
        + '</main></body></html>'
    )
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"预览：{OUTPUT}")


if __name__ == "__main__":
    main()
