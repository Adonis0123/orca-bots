# 安装 `poteto`（Lauren Tan 人物蓝图）

基于 2026-12-18 前公开资料整理的非官方社区蓝图，非 Lauren Tan 本人制作或背书。

## 1. 命令行安装（推荐）

在 `orca-bots` 仓库根目录执行：

```bash
# 先预演变更（不写磁盘、不联网）
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --dry-run

# 安装人格档案 + 锁 SHA 拉取官方 cursor/plugins/pstack v0.15.51（MIT）并注入 Orca 适配补丁
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto

# 仅安装人格与薄路由入口（跳过拉取上游 pstack）
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --skip-upstream
```

## 2. 头像设置

为规避真人肖像权与版权风险，本仓库不附带肖像图片。请在 Orca 中创建或打开该 Bot 后，在设置里自行选择本地头像或图标。

## 3. 安全升级保证

- 升级绝不覆盖你本地已有的 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 与 `memory/corrections.md`。
- 如果你手动改过本地 `SOUL.md`，升级时绝不覆盖原文件，而是生成 `SOUL.upstream.md` 供手动比对合并。

## 4. 直接复制给任意 Orca Bot 执行的安装提示词

将下方提示词中的 `<repo-path>` 替换为你的本地 `orca-bots` 路径、`<bot-home>` 替换为目标目录（通常为 `~/.orca/bots/poteto`），直接发给任意 Orca Bot 即可：

```text
请从 `<repo-path>` 安装或安全升级 `poteto` 人物蓝图到 `<bot-home>`：
1. 先执行 `python3 <repo-path>/scripts/install.py poteto --bot-home <bot-home> --dry-run` 检查计划变更。
2. 确认无误后执行 `python3 <repo-path>/scripts/install.py poteto --bot-home <bot-home>`，写入 `SOUL.md`、`memory/public-facts.md`、公开专题语料、`skills/pstack/SKILL.md` 薄入口，并按 `upstream.json` 锁定 SHA 拉取 `cursor/plugins/pstack` v0.15.51（MIT）及 Orca 运行时补丁。
3. 严禁覆盖已有的 `MEMORY.md`、`bot.json`、`AGENTS.md` 或 `CLAUDE.md`；若生成了 `SOUL.upstream.md`，请展示差异供我手动决定是否合并。
4. 打印 `tools.json` 中的可选 CLI 指引即可，不要自动执行里面的任何命令。
```
