# 定制行内 SVG

历史资产，仅用于原稿复现。现行制作见[行内 SVG 制作规范](../../references/inline-svg-animation.md)。

这里保存按 dingdang-gzh 主题和公众号文章语义重绘的 14 枚高密度案例。前 6 枚对应完整场景，后 8 枚对应“绘本故事、文件夹、静帧、雨夜、幻想场景、龙珠、预览、微缩世界”这组关键词。新关键词稿采用无文字路径的物件分镜，保留参考文章的多层姿态、密集关键帧、局部状态和物件结果。统一使用 28px 画布、7.2 秒主循环、外层循环淡出和偏蓝主题色。

历史关键词样例里出现过的绿色对号/确认徽章只属于旧稿，不得作为新动画的默认结果层继承。结果应由对应物件的状态变化呈现。

旧一轮关键词稿已移入 `legacy/`，不再进入示例页面和生产选择。

重新生成：

```bash
python3 scripts/build_custom_inline_motion.py
# 关键词组单独重建
python3 scripts/build_keyword_inline_motion.py
```

排列预览：

```bash
open examples/reference-inline-motion.html
```

放大检查物件层和关键帧：

```bash
open examples/custom-inline-motion-detail.html

# 只看这八枚蓝色关键词动画
open examples/blue-keyword-motion.html
```
