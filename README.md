# dingdang-gzh

「人造人十号」微信公众号写作 Skill：整理原稿、去 AI 味、排版、配图、封面、行内 SVG 动效，并保存和核对草稿。入口与完整流程见 [SKILL.md](SKILL.md)。

## 安装

```bash
ln -s /path/to/dingdang-gzh ~/.codex/skills/dingdang-gzh
python3 -m pip install -r requirements.txt
```

## 目录

- `SKILL.md`：入口、操作边界、工作流和硬性约定
- `references/`：写作、排版、组件、动效和草稿流程参考
- `assets/`：模板、顶部横幅、猫咪素材、封面参考和行内 SVG 成品
- `examples/`：生产基准样章及动效样例
- `scripts/`：校验、预览、渲染和草稿脚本
- `tests/`：无需微信账号的本地测试

## 更新

本仓库即 skill 工作目录。修改后提交并推送：

```bash
git add -A
git commit -m "update skill"
git push
```

其他机器拉取后，通过符号链接接入即可：

```bash
git pull
```
