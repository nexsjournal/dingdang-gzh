# 素材、封面和动画

## 公众号封面固定风格

除非用户当次另有要求，文章专属封面必须先查看 `assets/cover-style-reference.png` 和近期已发表文章封面，并按[封面生成规范](cover-generation.md)执行。视觉基准为浅蓝白纹理纸底，手绘彩铅与马克笔质感，蓝色和青绿色手写大标题、橙色点缀；同一只水彩三花猫围珊瑚红围巾、带金色小星星，不戴帽子、不穿羽绒服，角色与场景保持丰富手绘细节。构图通常为左侧文章主题大字、右侧猫咪及与文章有关的插画，文字和角色须考虑公众号裁切安全区。文字准确可读；不要改成扁平矢量、像素或通用卡通风。封面是独立于顶部横幅的素材。

最终封面必须是 `image_gen.imagegen` 生成的**完整含字位图**。标题、标点和短标签要在生成时由图像模型直接画出；不得生成无字底图后用 HTML/CSS、SVG、Canvas、Pillow 或设计软件补字，也不得用截图或模板拼装。

## 素材清单

- `assets/article-header.svg`：默认顶部横幅，800 × 128，左侧是两只围围巾的手绘三花猫，右侧苹方简体中粗体标题「你的AI学习搭子」逐字出现、停留，再渐变为大模型、芯片、Skill、电脑、手机和智能体六个无文字图标，图标淡出后循环；猫图已描摹为纯矢量路径，整幅 SVG 不含内嵌图片。
- `assets/article-header-pixel.gif`：与新横幅内容和动画一致的兼容 GIF，9.6 秒循环；SVG 在微信端失效时上传此文件。
- 顶部横幅与公众号封面是不同素材；用户提供的新 SVG 是顶部横幅的唯一默认源文件。
- `assets/cover-default.png`：默认横向备用封面，已更新为围巾水彩三花猫；仅在用户提供封面或明确接受备用封面时使用。
- `assets/mycat.png`：原项目猫咪照片；`assets/avatar-152.png` 是已发表文章个人 IP 卡片使用的头像；`assets/mascot/` 保存同一水彩角色的举手、思考、工作、探头和指示透明姿势，角色特征见素材目录说明。
- `assets/mascot/two-cats-header.svg`：顶部横幅左侧两只围围巾三花猫的纯矢量源；同名 PNG 保留为原始透明底参考。
- `assets/mascot/mascot-divider-head.png`：默认结尾分隔图，透明底、手绘风格的笑脸围巾三花猫头像；位于正文和脚注之后、文末落款上方。旧版像素摇头 SVG/GIF 留在 `assets/mascot/pixel-cat/` 作为历史素材。
- `assets/chapter-numbers/`：与已发表文章一致的浅灰章节编号，使用 `scripts/embed_chapter_number.py` 获取带固定宽高的 HTML 片段。
- `assets/reference-svg/AI学习搭子-动态横幅.svg`：用户提供的动态参考，观察字词、节点、闪烁和循环节奏。
- `assets/reference-svg/ego-social-autofill.svg`：近期文章中的实际案例，含 SVG 内嵌猫图和逐步出现的表单。它用于分析与回归，不应原样伪装成其他文章的真实截图。
- `examples/ego-social-autofill_兼容.gif`：上述案例的完整 GIF 兼容版本，猫咪与表单已共同烘焙；替换历史文章时仍需在微信草稿中检查后交由用户处理最终发表。

素材优先级：用户当次图片 / 原始截图 → 已有真实资料 → 自制 SVG 示意或相关概念图。只在解释确有帮助时配图；图示要改成当前文章的节点和短标签，不重复文章标题。多姿势猫咪应是同一角色，不要把不同姿势的整张拼贴当作独立素材。未提供真实界面时，明确标识示意，不制造虚假的操作结果。

封面优先用用户提供的最终图片；否则按[封面生成规范](cover-generation.md)调用 `image_gen.imagegen`，以参考图为风格基准生成与内容相关的完整横向含字封面，延续蓝色结构、红围巾和三花猫，按后台实际裁切框核查主体及文字安全区。`imagegen` 不可用时停下说明，不要改成拼图；只在用户提供或明确接受备用封面时使用 `assets/cover-default.png`。勿把横幅误当正文外封面或反过来。

## 文章末尾猫咪分隔

默认在正文及脚注之后居中插入静态笑脸围巾三花猫头像，下面仅放「人造人十号 · 你的AI学习搭子」，不加个人介绍卡片或额外致谢。运行 `python3 <SKILL_ROOT>/scripts/embed_cat_divider.py --save cat-divider.html` 生成完整的居中 PNG 与落款片段，默认显示宽度 120px、高度按原比例，可用 `--size` 调整宽度。data URI 仅供本地预览，进入微信须上传原始 PNG，检查尺寸和透明边缘；用户当次要求优先。

## SVG 到可靠的草稿图

已核对用户提供的[已发表文章](https://mp.weixin.qq.com/s/FjBAaWIQRJMUfZu0OtwYHg)：原稿 SVG 内以 `<image href="data:image/png;base64,...">` 放猫图，线上对应 `<image>` 保留但 `href` 和 `xlink:href` 已为空。这直接解释了该图中猫咪图层消失；本地解码成功不能证明微信保留内部图片。不要把 SVG 作为 `<img src="...svg">` 指望 SMIL 播放，也不要单凭浏览器预览宣布微信动画已验证。

保留 SVG 源文件；整幅 SVG 在微信端无法保留时，把**整幅动画**连同所有猫图层转成 GIF：

```bash
python3 <SKILL_ROOT>/scripts/render_svg_gif.py 图解.svg -o 图解.gif --duration 6 --fps 12 --width 640
```

需要 Python Pillow、Playwright 和本机可用的 Chromium/Chrome；脚本会逐帧推进 SVG 动画时钟、渲染完整画面并合成为 GIF。这里的 Playwright/Chromium 只用于本地离线文件渲染，不用于打开、登录或操作在线网页；任何交互式网页任务仍必须使用 `$ego-browser`。若资源有本地相对路径，脚本会尝试将本地 PNG/JPEG/GIF/WebP 纳入 SVG；拒绝外部网络资源。`--duration` 按原 SVG 的实际循环时长设置，完成后检查首帧、各阶段及循环，必要时调节分辨率和帧率。不能渲染时交付源 SVG、说明原因并用用户可接受的静态图兜底，不能报告为动态成功。

需要生成纯矢量的过程型大图时：

```bash
python3 <SKILL_ROOT>/scripts/create_process_motion.py \
  --labels "选题" "研究" "整理" "排版" "草稿" \
  --mode journey -o 过程图.svg
python3 <SKILL_ROOT>/scripts/render_svg_gif.py 过程图.svg -o 过程图.gif --duration 7.6 --fps 12 --width 640
```

`journey` 使用折线路径，`track` 使用水平轨道，`storyboard` 使用三幕场景且必须恰好 3 个标签。`storyboard` 的 `--domain documents|engineering|migration|bank|api|chat|rag|agent|development|deployment|automation|design` 只是基准样片；最终文章必须按正文真实对象、环境和状态重新绘制，不能只换标题后直接使用。样例输出带 `data-process-template="benchmark"`，验证器会阻止它直接进入草稿。以上产出均为纯矢量，不依赖 `<image>` 或 base64；当前位置使用单一闪电，不在大图中绘制角色。过程图前后也不再额外放置猫咪或其他装饰大图。整图保留一层灰色圆角范围边框，但不要再加文章层图片框。步骤签采用“左侧编号徽标 + 右侧阶段名”的横排结构，编号与文字不得重叠；Track 闪电贴在对应节点下方。数量、放置位置、业务场景设计按[过程型大图动效](process-motion.md)和 [Storyboard 场景设计](storyboard-composition.md)决定。

## 进入微信后的检查

公众号图片按手机 3 倍屏计算清晰度。2026-12-14 实测同一篇已发表文章，公众号静态 PNG 最多以约 `1080px` 宽提供，动画 GIF 固定以 `640px` 宽提供。手机内容区约 `350px` CSS 宽时，`1080px` 足够覆盖 3 倍屏，`640px` GIF 只有约 `1.83×`；因此 GIF 会被设备放大，即使源 SVG 很清晰，线上也会显得发虚。超过 640px 的 GIF 源图会在服务端缩回 640px，不能解决清晰度问题。

- 全宽界面截图从 `360px` CSS 视口以 DPR 3 采集，目标成图约 `1080px` 宽，再用 `width:430px;max-width:100%;height:auto` 控制正文显示。不要上传 430px 宽的 DPR 1 手机截图作为全宽主图。
- 宽幅过程动效按 `640px` 最终画布设计，而不是先画 1000 单位再整体缩小。关键标签在手机上应保持至少约 12–14px CSS 字号，必要时减少同屏步骤、改成两段或改为高分辨率静态图。
- 动效 GIF 默认至少 12fps。保存前运行 `python3 <SKILL_ROOT>/scripts/check_wechat_image_quality.py article_dingdang-gzh.html`；它会把低于 3 倍屏预算的静态图和低于 2 倍屏、12fps 的 GIF 标出来。
- 草稿和已发表页都要用约 390px、DPR 3 的移动端视口检查。滚动触发所有懒加载图片后，再比较 `naturalWidth / (显示 CSS 宽 × devicePixelRatio)`。静态图目标不低于 1；GIF 受 640px 上限影响，必须额外核对字号、线宽和播放节奏。

GIF 要作为图片上传到公众号并等待完成；SVG 源文件和本地 HTML 保留在文章目录。保存并重新打开草稿，检查所有图片实际出现，动画播放多个阶段、每个猫咪姿势都在；若 GIF 无法上传，按后台允许的尺寸重新导出后重传。仅本地打开成功、文件能解码、或一次静态截图正常都不足以证明微信内正常。

本地组装顶部横幅执行 `python3 <SKILL_ROOT>/scripts/embed_header.py --save header.html`，生成原生 SVG 片段并替换模板的 `{{顶部横幅}}`；平台不兼容时使用 `--format gif`，将新 GIF 作为图片上传。GIF 的 data URI 仅用于本地装配。需要制作兼容图时，以用户当前 SVG 为源运行 `render_svg_gif.py`，以 `--duration 9.6 --fps 12 --width 640` 输出到新路径，核查动画后再使用；不要擅自重建或覆盖用户提供的 SVG。

行内短语动画是用户要求的另一种用法，按[段落内 SVG 动效](inline-svg-animation.md)制作并逐篇验证；不要将整段文字无故烘焙为图片。公众号平台可能清洗 SVG 或其中的属性，发布前必须在实际草稿和可用的手机预览中检查；整幅图解失败时回到完整 GIF，不要只上传猫咪单张图而丢失图解。
