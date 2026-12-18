# 安装 `poteto`（Lauren Tan 人物蓝图）

基于 2026-12-18 前公开资料整理的非官方社区蓝图，非 Lauren Tan 本人制作或背书。

## 1. 让 AI 助手帮你一键安装（推荐）

直接复制下面这段提示词，发给 Orca、Claude Code、Codex、Grok、Antigravity 或 Cursor（无需手动替换占位符）：

```text
请帮我从 https://github.com/Adonis0123/orca-bots 安装或安全升级 `poteto` 人物蓝图到 `~/.orca/bots/poteto`：
1. 把 https://github.com/Adonis0123/orca-bots.git 克隆到临时目录（例如 `mktemp -d`）。
2. 如果当前在 Orca 里且 `poteto` 还没创建，先帮我建好（例如用 `orca bot create --offer --name poteto --purpose "Lauren Tan (poteto) 人物蓝图（来自 orca-bots）"`）或先跟我确认目标目录。
3. 先跑 `python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --dry-run` 检查计划变更。如果脚本提示目录里已有 `SOUL.md` 且缺少 `.orca-bots-install.json`，先读一眼内容：确认是 Orca 新建时的默认空白模板后再加 `--force-switch-slug` 安装（并把 `SOUL.upstream.md` 替换到 `SOUL.md`）；如果是我自己改过的内容，绝不覆盖，先给我看差异。
4. 确认无误后执行 `python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto`，写入 `SOUL.md`、`memory/public-facts.md`、公开专题语料、`skills/pstack/SKILL.md` 薄入口，并按 `upstream.json` 锁定 SHA 拉取 `cursor/plugins/pstack` v0.15.51（MIT）及 Orca 运行时补丁。
5. 严禁覆盖已有的 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 或 `memory/corrections.md`。打印 `tools.json` 中的可选 CLI 指引即可（不要自动执行里面的命令），验收 `SOUL.md` 和 `memory/public-facts.md` 已就位后删掉临时克隆目录。
```

## 2. 手动命令行安装

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# 先预演变更（不写磁盘、不联网）
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --dry-run

# 安装人格档案 + 锁 SHA 拉取官方 cursor/plugins/pstack v0.15.51（MIT）并注入 Orca 适配补丁
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto

# 仅安装人格与薄路由入口（跳过拉取上游 pstack）
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --skip-upstream
```

如果先在 Orca 里新建了同名 Bot，首次安装时加上 `--force-switch-slug`，安装完核对 `SOUL.md` 与 `SOUL.upstream.md` 后按需替换。

## 3. 头像设置

为规避真人肖像权与版权风险，本仓库不附带肖像图片。请在 Orca 中创建或打开该 Bot 后，在设置里自行选择本地头像或图标。

## 4. 安全升级保证

- 升级绝不覆盖你本地已有的 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 与 `memory/corrections.md`。
- 如果你手动改过本地 `SOUL.md`，升级时绝不覆盖原文件，而是生成 `SOUL.upstream.md` 供手动比对合并。
