# 输入与扩展内容

- Markdown、纯文本、网页富文本：保留标题层级、段落、链接、图片、引用、代码、事实和作者表达；仅推断必要的结构，不擅自补事实。读取或操作在线网页时先加载 `$ego-browser` 并按 `ego-browser skill` 的当前指南执行。每个新的公众号文章目标都新建独立 TaskSpace；同一篇文章的多个来源网页在该 Space 内处理。不要使用 Codex in-app Browser、Chrome、系统内置浏览器或 Playwright 打开在线页面。
- Word：`python3 <SKILL_ROOT>/scripts/extract_docx.py 输入.docx -o 原稿.md`。提取器不能完整保留超链接地址、行内图片顺序及复杂文本框；图片、链接、表格和合并单元格须与原件逐一对照并补齐。
- PDF：按页提取文字并检查原页；图表、双栏和页眉页脚可能导致漏项，必要时手动提取图片或标明待补。
- 列表、任务列表、脚注、公式、Mermaid、callout、高亮、次重点渐变高亮、代码块和画廊按 [扩展组件](extended-components.md) 表达；无序列表开头的加粗字段名及冒号转为主题蓝，其余解释保持深墨色；勾选框用样式和文本符号而非交互控件。代码围栏必须保留 info string 并映射为语言标签（`text/prompt` → `TEXT`，`md/markdown` → `MARKDOWN`，`py/python` → `PYTHON`）。Markdown 表格优先按扩展组件转换为带表头和边线的 flex 伪表格，保留每行每列；列过多时拆分呈现。公式与 Mermaid 应先本地渲染为图片，不能把待执行的 JS 交给公众号。
- 标题、摘要、署名、原文链接、引用出处与素材用途单独记录；不自动添加用户未给出的推广信息、原创声明或评论设置。
