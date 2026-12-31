# 保存与核对草稿

本 Skill 的终点是草稿箱。**不点击发表、群发、发布、定时发布或最终确认，也不调用发布接口**；最终操作由用户本人完成。

文章经过写稿或改写时，进入后台前先运行 `python3 <SKILL_ROOT>/scripts/check_article_voice.py article.md`，修复两代 AI 模板、客服免责腔、伪口语装活人套话和明显节奏问题，再朗读开头、转折和结尾；自动检查通过不等于文章已经像作者说话。只排版既有原文时跳过文风检查。随后运行 `python3 <SKILL_ROOT>/scripts/validate_gzh_html.py 正文.html --require-emphasis --require-typography`。验证器会强制正文保持 17px、行高 2、字重 400、`#1C1F26`、0.3px 字距和根容器左右各 8px；同时按正文中文字符数检查硬下限：不足 800 字时绿色、浅黄各至少 3 处且动画至少 3 个；800–2000 字各至少 4 处且动画至少 4 个；2000–4000 字至少 6 处绿色、6 处浅黄和 5 个动画；超过 4000 字至少 8 处绿色、8 处浅黄和 6 个动画。缺少绿色主重点、浅黄次重点或真正带 SMIL 的正文行内动画时，先回到 [重点与动画规划](emphasis-and-motion-planning.md) 补齐并重新预览，不能直接存草稿。文章包含过程展示时再加 `--require-process-motion`，按[过程型大图动效](process-motion.md)和 [Storyboard 场景设计](storyboard-composition.md)核对短文 1 个、中长文 2 个、超长文 3 个。生成器样片带有 `data-process-template="benchmark"`；最终正文必须根据该文章的真实对象和状态重绘并移除标记，验证器发现基准样片时会阻止进入草稿。

## 微信后台

1. 先加载 `$ego-browser`。按该 Skill 的要求执行 `ego-browser skill`。这是新的公众号目标时，新建独立 TaskSpace，并记录打印出的 `taskSpaceId`：

   ```js
   const task = await taskSpace("公众号：<文章短标题>");
   const page = task.page("p1");
   await page.goto("https://mp.weixin.qq.com/");
   console.log({ taskSpaceId: task.spaceId, page: page.label });
   ```

   不得复用用户当前打开的其他 Space 或其他文章的 Space。同一篇草稿在后续回复中继续时，按记录的 `taskSpaceId` 恢复该 Space；若 Space 仍存在但卡住，应在原地检查或 `handOff()`，不能新建一个 Space 绕过。使用该 Page 核对当前公众号；若未登录或需要扫码、验证码，让用户本人在同一 Space 中完成，再继续。不要改用 Codex in-app Browser、Chrome、系统内置浏览器或 Playwright 操作后台。
2. 在草稿箱创建图文；填写标题、作者、摘要和必要的来源链接。不能臆造原创声明、留言设置等。
3. 粘贴本地预览中的正文。本地图片、data URI、SVG 内图片未必被微信接收，逐项上传原始图片或 GIF，等待后台上传完成。必要时用微信后台的图片上传和替换能力。顶部 SVG 如未保留或不能播放，改用新横幅 GIF 并作为真实动图上传。行内动效按[词位规范](inline-svg-animation.md)核对。词字、词位或播放失效时，到 `article.md` 找回相应原词，在句中恢复普通文字并复查。
4. 上传按[封面生成规范](cover-generation.md)得到的完整封面，检查真实裁切和标题逐字可读。该文件必须是 `image_gen.imagegen` 直接生成的含字成图，不能用后台素材或本地排版临时拼合。上传后必须处理 **1:1 小方图裁切**：在封面的 1:1 / 小方图裁切界面，把裁切位置调到最右侧，直到右边缘与封面右边缘对齐，让整只猫和右侧插图完整进入方图；不要保留默认的居中或左侧位置。保存后回到草稿列表或发表记录看缩略图，缩略图应显示完整插图而不是左侧标题；仍显示标题、半只猫或空白时，重新裁切并复核。随后点「保存」或「保存草稿」，不要触碰与公开发表或群发有关的按钮。
5. 继续在同一 ego-browser 会话中重新打开保存的草稿，在后台预览 / 手机布局检查：标题摘要、封面与 1:1 缩略图、段落、首中末章节与标题和日期区域的左右外沿对齐情况、图片加载、顶部横幅和行内动效的多个时刻、结尾静态猫头和落款文字。静态猫头应作为 PNG 上传。微信正文页面本身带约 16px 留白，正文根容器默认在每侧再加 8px，合计约 24px；若实际预览未与标题区域对齐，调整**根容器**后重新保存。不要把本地预览或保存提示当作微信端完整核验。
6. 若平台要求发送预览消息，仅在用户明确要求发送预览时进行；否则交付草稿供用户查看。记录账号、标题、保存状态、核验结果及未完成项，不保存令牌、登录态或密码。
7. 浏览器工作完成后调用 `finish()`。通常使用 `await task.finish({ keep: [] })` 关闭中间页面和 Space；若用户明确要求浏览器停留在可继续处理的草稿页，只保留最终结果 Page，关闭其余标签，并告知用户保留的是哪个 Page。不要为了“以后可能还要用”长期保留无关 Space。

## 草稿 API（有接口权限时的可选路径）

参考微信官方 [新建草稿](https://developers.weixin.qq.com/doc/subscription/api/draftbox/draftmanage/api_draft_add.html) 与后台当前接口文档。API 与网页编辑器接收的图片来源、大小及标签支持可能不同：先按公众号现行规则上传正文图片取得微信可用 URL、上传封面取得 `thumb_media_id`，再用 `scripts/wechat_draft.py` 创建并读取草稿；不能把 data URI / 本地路径直接当作上传成功。对 GIF 或 SVG 的支持有疑问时，优先走微信后台并实际复核。

API 只接收整张封面，不能指定 1:1 小方图的裁切位置。走 API 创建草稿后，仍要回到网页后台把方图裁切调到最右，并在草稿列表或发表记录复核缩略图；不能因为接口返回成功就跳过这一步。

```bash
# token 只通过当前进程环境变量提供，不写入文件、日志或命令参数。
python3 <SKILL_ROOT>/scripts/wechat_draft.py --html 正文.html --title '文章标题' --thumb-media-id '封面素材ID'
# 本地检查无误、确认账号与接口权限后，执行创建草稿：
python3 <SKILL_ROOT>/scripts/wechat_draft.py --html 正文.html --title '文章标题' --thumb-media-id '封面素材ID' --create
```

`WECHAT_ACCESS_TOKEN` 须事先安全设置；不要求用户在聊天里发送密钥。脚本只实现草稿新增和读取，不含发表接口；默认只检查、不请求网络。创建后尝试读取核对；脚本会比较 SVG 动画节点及关键参数是否被清洗，但 API 读取成功仍不等于手机端显示验证。若创建请求超时或响应不明，先查草稿箱再决定下一步，禁止盲目重试造成重复草稿。
