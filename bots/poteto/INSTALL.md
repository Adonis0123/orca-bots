# 安装 `poteto`（Lauren Tan 人物蓝图）

基于 2026-12-18 前公开资料整理的非官方社区蓝图，非 Lauren Tan 本人制作或背书。

## 1. 让 AI 助手帮你一键安装（推荐）

直接复制下面这段提示词，发给 Orca、Claude Code、Codex、Grok、Antigravity 或 Cursor（无需手动替换占位符）：

```text
请帮我从 https://github.com/Adonis0123/orca-bots 安装或安全升级 `poteto` 人物蓝图到 `~/.orca/bots/poteto`：
1. 把 https://github.com/Adonis0123/orca-bots.git 克隆到临时目录（例如 `mktemp -d`）。
2. 先检查 `orca bot list` 和 `~/.orca/bots/poteto` 是否已有该 Bot。若尚未创建，切勿提前写目录（否则之后在 Orca 新建同名 Bot 可能生成 `poteto-2`）：若你正在已有 Bot 对话内，可发 `orca bot create --offer --name poteto --purpose "Lauren Tan (poteto) 人物蓝图（来自 orca-bots）"`；若在普通工作区会话或终端里（该命令会报 `Run this from a bot's chat`），先引导我在 Orca 左侧 Bots 栏点 `+ -> 新建 bot`，名称填 `poteto` 且身份留空，建好后再继续。
3. 先跑 `python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto --dry-run` 检查计划变更。对身份留空的新建空 Bot，`install.py` 会自动识别 Orca 默认空白 `SOUL.md`/`MEMORY.md`（显示 `replaced-starter` / `seeded-over-starter`），无需 `--force-switch-slug`。若 `SOUL.md` 已含自定义内容（如 `--purpose` 写入的简介）且缺少 `.orca-bots-install.json`，先给我看内容再确认是否加 `--force-switch-slug`；若把 `SOUL.upstream.md` 替换到 `SOUL.md`，随后补跑一次 `--skip-upstream` 记录 SHA-256。
4. 确认无误后执行 `python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto`，写入 `SOUL.md`、`memory/public-facts.md`、公开专题语料、`skills/pstack/SKILL.md` 薄入口，并按 `upstream.json` 锁定 SHA 拉取 `cursor/plugins/pstack` v0.15.51（MIT）及 Orca 运行时补丁。
5. 严禁覆盖已有的自定义 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 或 `memory/corrections.md`。打印 `tools.json` 中的可选 CLI 指引即可（不要自动执行里面的命令），验收 `SOUL.md` 和 `memory/public-facts.md` 已就位后删掉临时克隆目录。
6. （可选）如果我也希望换上她当前的 X 头像，请按 `bots/poteto/sources.example.json` 中的 `x.handle`（`poteto`）在本机临时拉取最新头像，通过 Orca 的「编辑 bot 头像 -> 上传」完成设置（绝不把图片提交进 `orca-bots`），完成后删除临时文件。
```

## 2. 手动命令行安装

先在 Orca 左侧 Bots 栏点击 `+ -> 新建 bot`，名称填 `poteto` 且把「身份」留空，再运行：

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

建空 Bot 时若把「身份」留空，`scripts/install.py` 会自动识别并替换 Orca 默认空白 `SOUL.md` 与 `MEMORY.md`，无需加额外参数。若建 Bot 时填了自定义身份，首次安装需加 `--force-switch-slug`，核对替换 `SOUL.md` 后再运行一次 `--skip-upstream` 记录 SHA-256。

## 3. 头像设置

为规避肖像权与版权风险，本仓库不附带头像图片。在 Orca 中创建该 Bot 后，可直接选择内置图标，或按 `bots/poteto/sources.example.json` 记录的 `x.handle`（`@poteto`）在本机临时拉取她当前的 X 头像，点击**编辑 bot 头像 -> 上传**完成配置并删除临时文件（切勿将头像提交进 `orca-bots`）。

## 4. 安全升级保证

- 升级绝不覆盖你本地已有的 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 与 `memory/corrections.md`。
- 如果你手动改过本地 `SOUL.md`，升级时绝不覆盖原文件，而是生成 `SOUL.upstream.md` 供手动比对合并。
