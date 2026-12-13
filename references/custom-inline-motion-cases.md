# dingdang-gzh 定制行内动画案例

> 历史实现记录。新稿与新词统一使用[现行规范与 16 枚基准](inline-svg-animation.md)。

定制源文件放在 assets/custom-inline-motion/，统一使用 28px 画布、7.2 秒主循环、外层循环淡出层和主题蓝/浅蓝配色。它们直接沿用参考文章的高密度实现，节点量约 48–118 个，变换层约 19–70 个，包含局部物件、颜色状态、粒子、遮挡和结果层。

实际行内尺寸预览见 examples/reference-inline-motion.html，完整放大检查见 examples/custom-inline-motion-detail.html，八枚蓝色关键词动画单独见 examples/blue-keyword-motion.html。

| 文件 | 语义 | 适合的句子 |
| --- | --- | --- |
| custom-prompt-to-timeline.svg | 提示词进入时间线，任务开始执行 | “把文案和素材交给 Agent” |
| custom-voice-cut.svg | 声波进入剪辑框，字幕线逐行生成 | “先完成口播粗剪” |
| custom-split-versions.svg | 一份素材分成多个版本 | “同一条素材继续做多版” |
| custom-fill-footage.svg | 空白画面被生成素材补齐 | “缺画面时调用模型补一段” |
| custom-cat-storybook.svg | 两页纸和两只猫站起来 | “把两只猫的故事做成绘本” |
| custom-source-to-publish.svg | 本地素材经过预览后进入发布状态 | “从素材到可发布草稿” |
| keyword-storybook.svg | 纸页打开，城堡、树屋和星点逐层站起 | “把它做成绘本故事” |
| keyword-folder.svg | 文件夹打开，三层素材卡滑出并整理到轨道 | “素材都在文件夹里” |
| keyword-still-frame.svg | 取景框锁定，快门转动后画面停在一帧 | “先截一张静帧” |
| keyword-rainy-night.svg | 雨线落下，窗光、屋顶和水面倒影依次出现 | “做一个雨夜” |
| keyword-fantasy-scene.svg | 拱门打开，浮岛、星点和中心光源组成幻想场景 | “进入幻想场景” |
| keyword-dragon-ball.svg | 中心光球旋转，七颗星点沿轨道聚拢 | “做一个龙珠” |
| keyword-preview.svg | 播放窗口、扫描线和时间线推进到预览完成 | “先预览一下” |
| keyword-miniature-world.svg | 盒中小屋、树和道路逐层亮起，形成微缩世界 | “做一个微缩世界” |

## 用法

```html
<span leaf="">把口播素材交给 Agent</span>
<svg ... data-inline-motion="custom-voice-cut" aria-hidden="true">...</svg>
<span leaf="">，先完成粗剪。</span>
```

动画位置可以放在动词之后、分句末或整句之后。长句需要表达关系时，优先把动画放在分句末，不要机械塞在关键词后面。

## 迁移原则

1. 先写清楚动画表达的动作因果，再决定图形。
2. 用主体姿态和物件状态变化承担语义；不要默认加绿色对号或悬浮确认徽章。
3. 复杂动作拆成进入、主运动、局部细节、结果状态和退场。
4. 同一文章里的定制动画保持相同的蓝色主体、浅蓝承托和橙色动作；绿色只用于确实表达通过或完成的局部状态，不作为默认结果色。
5. 正文文字永远保留在 SVG 外，避免复制、搜索和微信清洗后丢字。
6. 不要把定制稿压缩成十几个矩形和几个圆点。参考风格的精致感来自真实物件的多层姿态、局部关键帧和状态变化。
