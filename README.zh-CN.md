# <img src="./docs/brand/orca-bots-icon.svg" width="36" height="36" align="absmiddle" alt="" /> orca-bots

[English](README.md) | 简体中文

面向 Orca 及兼容多 Agent IDE 的开源**人物 Bot 蓝图仓库**。每个蓝图将一手公开资料蒸馏的人格档案（`SOUL.md` + `memory/`）、锁定 40 位 Commit SHA 的上游技能源（`upstream.json`）、声明式零密钥工具箱（`tools.json`）以及跨平台动态监控模板（`sources.example.json`）打包在一起，支持零依赖一键安装与安全升级。

> **免责声明（使用前请先阅读）**
> - **非本人制作、无官方背书**：本仓库内所有人物蓝图均由社区基于公开资料独立整理，并非由人物本人或其所在公司制作、审阅、授权或背书。
> - **仅基于公开资料、不代表本人立场**：全部事实、心智模型与表达样本均来自公开渠道（开源仓库、公开演讲、技术文章、播客与公开动态）。Bot 输出属于 AI 模拟推演，**不代表**人物本人的真实立场、个人意见或专业承诺。
> - **不收录真人肖像图**：为避免肖像权与版权风险，本仓库不存放任何真人头像照片；安装后可在 Orca 设置中自行配置本地头像。
> - **权利人快速下架通道**：如果您是相关人物本人或权利方，希望修改或下架某个蓝图，请提交标题为 `Takedown Request: <slug>` 的 GitHub Issue 或联系仓库维护者，我们将在核实后尽快移除。

---

## 已收录人物蓝图

全部蓝图统一登记在 `bots-index.json`，支持按领域扩展（`engineering` / `design` / `founders`）：

| Slug | 人物 | 领域分类 | 上游技能数 | 工具箱 | 简介 |
| --- | --- | --- | ---: | :---: | --- |
| [`mattpocockuk`](bots/mattpocockuk/) | Matt Pocock (`@mattpocockuk`) | `engineering` | 36（27 主推 + 9 beta） | 有 | 英国 TypeScript 与 AI 编程教育者；先刹车后加速的软件工厂、深灰盒架构与 `mattpocock/skills` v1.3.2 |
| [`poteto`](bots/poteto/) | Lauren Tan (`@poteto`) | `engineering` | 60（17 顶层 + 24 原则 + 19 扩展） | 有 | Principal Engineer；倒金字塔确定性验证、代码库园艺治理与官方 `cursor/plugins/pstack` v0.15.51 |
| [`emilkowalski`](bots/emilkowalski/) | Emil Kowalski (`@emilkowalski`) | `design` | 23（23 技能 + 10 配套参考） | 有 | 设计工程师与教育者（`aiforui.dev`、`animations.dev`、Sonner、Vaul）；克制动效、60fps 微交互工艺与 `emilkowalski/skills` v1.0.0 |
| [`karrisaarinen`](bots/karrisaarinen/) | Karri Saarinen (`@karrisaarinen`) | `design` | 0（纯人格 + Linear MCP 指引） | 有 | Linear 联合创始人兼 CEO（前 Airbnb DLS、Coinbase）；产品品味、需求取舍、周期性设计重置与 AI 工作台 |
| [`kanekallaway`](bots/kanekallaway/) | Kane Kallaway (`@kanekallaway`) | `founders` | 15（15 个 MIT 技能 + Orca 适配层） | 有 | 内容策略师、Sandcastles AI / Wavy Labs 创始人；三层 Hook 对齐、指标层级、内容时长与 `sandcastles-ai/plugins` v1.0.10 |
| [`jennyhoyos`](bots/jennyhoyos/) | Jenny Hoyos (`@JennyHoyos`) | `founders` | 0（纯人格 + `yt-dlp` CLI 指引） | 有 | YouTube Shorts 创作者与内容工作室创始人（1200 万+订阅）；1 秒视觉 Hook、逐秒留存拆解、五年级可读性与 Shorts 变现账本 |
| [`deepnight`](bots/deepnight/) | Sébastien Bénard (`@deepnightfr`) | `design` | 0（纯人格 + `git`/`gh`/`rg` CLI 指引） | 有 | 独立游戏开发者、Deepnight Games 创始人（前《死亡细胞》主设/主程、Nuclear Blaze、Tenjutsu、`LDtk`）；智能作弊式 2D 手感、无情砍需求与混合关卡生成 |
| [`sagihaviv`](bots/sagihaviv/) | Sagi Haviv (CGH) | `design` | 0（纯人格 + `logo-proof-critique` 技能与矢量 CLI 指引） | 有 | CGH 合伙人与 SVA 视觉识别讲师；识别而非传达、三大客观商标准则、纯字体标优先与黑白剪影/直接套用测试 |

后续继续扩展工程（`engineering`）、设计（`design`）或创始人（`founders`，如马斯克等）蓝图时，直接沿用同一套目录结构、安装脚本和卫生门禁。

---

## 物理隔离架构

`orca-bots` 将**可公开复用的蓝图内容**与**本机私有运行态**彻底隔开：

- **由蓝图管理（支持安全升级）**：`SOUL.md`、`memory/public-facts.md`、公开专题语料（`memory/casebook.md`、`memory/voice.md`、`memory/genealogy-timeline.md`）、`skills/` 下的原创薄适配层，以及通过 `upstream.json` 锁 SHA 拉取的外部技能。
- **归本机与 Orca 独占（升级绝不覆盖）**：`MEMORY.md`（仅首次安装时从 `MEMORY.seed.md` 生成）、`bot.json`、`AGENTS.md`、`CLAUDE.md`、`memory/corrections.md`、本地日志与同步游标。
- **`SOUL.md` 冲突保护**：`scripts/install.py` 会把上次安装的 `SOUL.md` SHA-256 记在 `.orca-bots-install.json`。如果你改过本地 `SOUL.md`，升级时绝不覆盖，而是写出 `SOUL.upstream.md` 供手动合并。

---

## 安装方式

### 前置步骤：先在 Orca 里新建空 Bot

Orca 通过界面或卡片确认来注册 Bot。直接把文件写进 `~/.orca/bots/<slug>` **不会**让 Bot 自动出现在 Orca 左侧栏，后续在界面新建同名 Bot 时还可能因目录已占用而被改建成 `<slug>-2`。

请按当前所处会话先创建空 Bot：

1. **在 Orca 界面新建（推荐，任何场景通用）**：点击左侧 Bots 栏的 `+`（**新建 bot 或群组 -> 新建 bot**），名称填对应 slug（如 `mattpocockuk`、`poteto`、`emilkowalski` 或 `karrisaarinen`），**身份/简介留空**，选好运行电脑（本机或 WSL）与智能体/模型，点击**创建**。
2. **仅在已有 Bot 对话内可用**：执行 `orca bot create --offer --name <slug> --purpose "..."` 并在聊天卡片中点击确认。注意：在普通工作区会话或终端里运行 `orca bot create --offer` 会直接报错 `Run this from a bot's chat`，Orca 也没有静默新建 Bot 的 CLI 命令。

如果新建空 Bot 时把「身份」留空，首次运行 `scripts/install.py` 会自动识别 Orca 生成的默认空白 `SOUL.md` 和 `MEMORY.md`，无需加 `--force-switch-slug` 即可干净写入正式蓝图与种子记忆（`bot.json`、`AGENTS.md`、`CLAUDE.md` 保持不动）。如果创建时填过自定义身份或手动改过 `SOUL.md`，脚本会默认保护原文件：需加 `--force-switch-slug` 安装并核对生成的 `SOUL.upstream.md`，手动替换 `SOUL.md` 后再运行一次 `--skip-upstream` 即可把新 SHA-256 写入 `.orca-bots-install.json`，让后续升级自动生效。

### 方式一：让 AI 助手帮你一键安装（推荐）

直接复制下面这段提示词，发给 Orca、Claude Code、Codex、Grok、Antigravity 或 Cursor（把 `mattpocockuk` 换成 `poteto`、`emilkowalski`、`karrisaarinen` 或 `bots-index.json` 里的其他 slug）：

```text
请帮我从 https://github.com/Adonis0123/orca-bots 安装或安全升级 `mattpocockuk` 人物 Bot：
1. 把 https://github.com/Adonis0123/orca-bots.git 克隆到临时目录（例如 `mktemp -d`），先跑 `python3 scripts/install.py --list` 确认 `mattpocockuk` 蓝图存在。
2. 先检查 `orca bot list` 和 `~/.orca/bots/mattpocockuk` 是否已有该 Bot。若尚未创建，切勿提前写目录（否则之后在 Orca 新建同名 Bot 可能生成 `mattpocockuk-2`）：若你正在已有 Bot 对话里，可发 `orca bot create --offer --name mattpocockuk --purpose "Matt Pocock 人物蓝图（来自 orca-bots）"`；若在普通会话或终端里（该命令会报 `Run this from a bot's chat`），先引导我在 Orca 左侧栏点 `+ -> 新建 bot`，名称填 `mattpocockuk` 且身份留空，建好确认目录后再继续。
3. 先跑 `python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run` 让我看变更计划。对身份留空的新建空 Bot，`install.py` 会自动识别 Orca 默认空白 `SOUL.md`/`MEMORY.md`（显示 `replaced-starter` / `seeded-over-starter`），无需 `--force-switch-slug`。若 `SOUL.md` 含自定义内容（如 `--purpose` 写入的简介）且缺少 `.orca-bots-install.json`，先给我看内容再确认是否加 `--force-switch-slug`；若把 `SOUL.upstream.md` 替换到 `SOUL.md`，随后补跑一次 `--skip-upstream` 记录 SHA-256。
4. 确认后去掉 `--dry-run` 正式安装，确保不改动已有的自定义 `MEMORY.md`、`bot.json`、`AGENTS.md`、`CLAUDE.md` 和 `memory/corrections.md`。
5. 验收目标目录里的 `SOUL.md` 和 `memory/public-facts.md` 已就位，只打印 `tools.json` 里的手动配置建议（不要自动执行里面的命令），完成后删掉临时克隆目录。
6. （可选）如果我也希望同步换上人物当前的 X 头像，请从 `bots/mattpocockuk/sources.example.json` 读取 `x.handle`，在本机临时下载最新头像后通过 Orca 的「编辑 bot 头像 -> 上传」完成设置（绝不把图片提交进 `orca-bots`），完成后删掉临时图片。
```

每个蓝图目录也附带了独立安装说明：[`bots/mattpocockuk/INSTALL.md`](bots/mattpocockuk/INSTALL.md)、[`bots/poteto/INSTALL.md`](bots/poteto/INSTALL.md)、[`bots/emilkowalski/INSTALL.md`](bots/emilkowalski/INSTALL.md)、[`bots/karrisaarinen/INSTALL.md`](bots/karrisaarinen/INSTALL.md)、[`bots/kanekallaway/INSTALL.md`](bots/kanekallaway/INSTALL.md)、[`bots/jennyhoyos/INSTALL.md`](bots/jennyhoyos/INSTALL.md)、[`bots/deepnight/INSTALL.md`](bots/deepnight/INSTALL.md) 与 [`bots/sagihaviv/INSTALL.md`](bots/sagihaviv/INSTALL.md)。

### 方式二：零第三方依赖 Python 3 脚本（手动命令行）

仅需 Python 3.9+ 标准库（有 `git` 时支持 sparse-checkout，无 `git` 自动退回 tarball 下载）。

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# 查看已收录人物列表
python3 scripts/install.py --list

# 预演安装计划（不写磁盘、不联网）
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run

# 安装（或安全升级）人物蓝图及锁版本上游技能
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto
python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski
python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen
python3 scripts/install.py kanekallaway --bot-home ~/.orca/bots/kanekallaway
python3 scripts/install.py jennyhoyos --bot-home ~/.orca/bots/jennyhoyos
python3 scripts/install.py deepnight --bot-home ~/.orca/bots/deepnight
python3 scripts/install.py sagihaviv --bot-home ~/.orca/bots/sagihaviv

# 仅安装人格与薄适配层（跳过拉取外部上游技能）
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --skip-upstream
```

先在 Orca 新建空 Bot 且把「身份」留空时，`scripts/install.py` 会自动识别默认空白模板 `SOUL.md` 与 `MEMORY.md`，直接安装即可，无需额外参数。如果建 Bot 时填了自定义身份，首次安装需加 `--force-switch-slug`，比对 `SOUL.md` 与生成的 `SOUL.upstream.md` 并替换后，再跑一次 `--skip-upstream` 同步 SHA-256。

**可选头像配置**：出于肖像权与版权保护，`orca-bots` 绝不收录头像图片。如果希望本机 Bot 使用人物在 X 上的最新头像，可按 `bots/<slug>/sources.example.json` 里的 `x.handle` 在本机临时拉取头像图片，在 Orca 中点击**编辑 bot 头像 -> 上传**完成设置，用完删除临时文件。

### 方式三：安装建新名人技能（`create-persona-bot`）

本仓库在 [`skills/create-persona-bot/SKILL.md`](skills/create-persona-bot/SKILL.md) 提供了标准化创建名人 Bot 的完整技能（含「半小时轻快试聊版」与「6 步高保真标杆版」含封存集盲评流程）：

```bash
npx skills add Adonis0123/orca-bots --skill create-persona-bot
# 或从本地克隆路径安装：
npx skills add ./path/to/orca-bots --skill create-persona-bot
```

也可以直接发给 AI 助手帮你装：

```text
请帮我从 https://github.com/Adonis0123/orca-bots 安装 `skills/create-persona-bot` 技能到我的本机技能目录（有 `npx skills` 时直接跑 `npx skills add Adonis0123/orca-bots --skill create-persona-bot`，否则从临时克隆拷贝并清理临时目录），完成后确认 `SKILL.md` 和 `templates/` 可读。
```

---

## 工具箱与安全边界

每个蓝图可通过 `tools.json`（`schemaVersion: 1`，含 `mcpHttp` 与 `cliHints`）声明配套工具，并受 CI 确定性门禁强制约束：

1. **严格零密钥**：禁止写入任何 API Key、`Bearer` 令牌、URL query 密钥、本机绝对路径或本机端口（`localhost` / `127.0.0.1`）。
2. **绝不静默执行本地命令**：`scripts/install.py` 读取 `tools.json` 后只打印清晰的人工配置指引（如 `orca bot tools add` 建议或可选 CLI 检查命令），绝不擅自安装依赖、注册远程 MCP 或执行本地脚本。
3. **上游技能强锁 40 位 SHA**：`upstream.json` 必须锁死精确 40 位十六进制 Git Commit SHA 并保留上游 `LICENSE`，不在本仓库整包搬运第三方技能源码。

---

## 贡献新的人物蓝图

1. 阅读 [`skills/create-persona-bot/SKILL.md`](skills/create-persona-bot/SKILL.md)，并套用 [`skills/create-persona-bot/templates/`](skills/create-persona-bot/templates/) 里的模板。
2. 在 `bots/<slug>/` 下补齐 `SOUL.md`、`MEMORY.seed.md`、`memory/public-facts.md`、`upstream.json`、`tools.json`、`sources.example.json`、`INSTALL.md`，以及必要的原创薄适配层 `skills/`。
3. 在 `bots-index.json` 登记元信息（`category` 选 `engineering`、`design` 或 `founders`）。
4. 若需从本机已有 Bot 增量回导纯公开改动，请使用严格白名单导出脚本：
   ```bash
   python3 scripts/export_public.py --bot <slug> --bot-home ~/.orca/bots/<slug> --repo-root . --dry-run
   ```
5. 提交 PR 前本地跑通全部卫生门禁与单元测试：
   ```bash
   python3 scripts/check_hygiene.py
   python3 -m unittest discover -s tests -p 'test_*.py' -v
   ```

许可协议与第三方归属见 `LICENSE` 和 `THIRD-PARTY-NOTICES.md`。
