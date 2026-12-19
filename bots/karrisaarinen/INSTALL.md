# Installing `karrisaarinen` (Karri Saarinen Persona Blueprint)

Unofficial community persona blueprint based strictly on public work through 2026-12-19. Not created, reviewed, or endorsed by Karri Saarinen or Linear. Outputs are AI simulations and do not represent the real person's views or private positions.

> **Upstream Skills Note:** `upstream.json` is intentionally empty (`[]`) because Karri Saarinen does not publish a public persona skill repository (his GitHub account `ksaa` contains only historical forks). Installing this blueprint copies only the four-layer distilled persona (`SOUL.md`, `MEMORY.seed.md`, and `memory/*.md`) and prints optional zero-secret toolbox guidance from `tools.json`.

## 1. Let Your AI Agent Install It (Recommended)

Paste this prompt directly into Orca, Claude Code, Codex, Grok, Antigravity, or Cursor (no placeholders to edit):

```text
Install or safely upgrade the `karrisaarinen` persona blueprint from https://github.com/Adonis0123/orca-bots into `~/.orca/bots/karrisaarinen`:
1. Clone https://github.com/Adonis0123/orca-bots.git into a temporary directory (e.g., `mktemp -d`).
2. Check `orca bot list` and `~/.orca/bots/karrisaarinen`. If the `karrisaarinen` bot does not exist yet in Orca, do NOT write `~/.orca/bots/karrisaarinen` first (or Orca may later create `karrisaarinen-2`). Inside an existing bot chat, propose it with `orca bot create --offer --name karrisaarinen --purpose "Karri Saarinen persona blueprint from orca-bots"`; in a regular workspace chat or terminal (`orca bot create --offer` fails outside a bot chat), ask me to click `+ -> New bot` in Orca's Bots sidebar, name it `karrisaarinen`, leave the identity field blank, and confirm before proceeding.
3. Run `python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen --dry-run` first and review the planned changes with me. For a blank Orca bot (identity left empty), `install.py` automatically detects Orca's untouched starter `SOUL.md` and `MEMORY.md` (`replaced-starter` / `seeded-over-starter`) with no `--force-switch-slug` needed. If `SOUL.md` already has custom text (such as a `--purpose` line) without `.orca-bots-install.json`, inspect it first: only pass `--force-switch-slug` after confirming with me, and if I replace `SOUL.md` with `SOUL.upstream.md`, re-run once to record its SHA-256.
4. Run `python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen` to install `SOUL.md`, `MEMORY.md` (seeded once from `MEMORY.seed.md`), and the four public memory files (`public-facts.md`, `casebook.md`, `voice.md`, `genealogy-timeline.md`). `upstream.json` is empty, so no external skill repositories are downloaded.
5. Never overwrite existing custom `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, or `memory/corrections.md`. Print the `tools.json` guidance (including the optional official Linear read-only MCP endpoint `https://mcp.linear.app/mcp/readonly` via local OAuth 2.1) without executing any extra setup commands automatically, verify `SOUL.md` and all four `memory/*.md` files exist, and remove the temporary clone.
6. (Optional) If I ask to use his current X profile picture, read `x.handle` (`karrisaarinen`) from `bots/karrisaarinen/sources.example.json`, fetch the latest avatar to a local temp file, upload it via Orca's Edit bot avatar -> Upload flow (never commit images into `orca-bots`), and delete the temp file afterward.
```

## 2. Manual CLI Install

First create an empty `karrisaarinen` bot in Orca (`+ -> New bot` in the Bots sidebar, leave the identity field blank), then run:

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# Preview changes first
python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen --dry-run

# Install (or safely upgrade) the persona blueprint (upstream.json is empty; zero external skills fetched)
python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen
```

If you left the identity field blank when creating the bot in Orca, `scripts/install.py` automatically replaces Orca's untouched starter `SOUL.md` and `MEMORY.md` without needing `--force-switch-slug`. If you entered a custom identity/purpose, pass `--force-switch-slug`, compare `SOUL.md` with `SOUL.upstream.md`, and after replacing `SOUL.md` re-run once so future upgrades track its SHA-256.

## 3. Optional Toolbox (Linear Read-Only MCP)

`bots/karrisaarinen/tools.json` declares optional local CLI hints (`git`, `rg`, `gh`, `orca`) and Linear's official zero-secret read-only MCP endpoint (`https://mcp.linear.app/mcp/readonly`). Nothing is registered automatically during install. If you want the bot to inspect real Linear issues, projects, or cycles during product critiques, configure the endpoint manually in Orca or your MCP client and authenticate locally via OAuth 2.1.

## 4. Avatar Setup

No portrait photo or avatar image is committed to this repository to respect likeness and copyright boundaries. After creating the bot in Orca, configure your own local avatar inside Orca's bot settings, or fetch the latest profile picture locally from the `x.handle` (`@karrisaarinen`) recorded in `bots/karrisaarinen/sources.example.json`, upload it via **Edit bot avatar -> Upload**, and delete the temporary download.

## 5. Safe Upgrades

- `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, and `memory/corrections.md` are never overwritten by upgrades.
- If you edit `SOUL.md` locally, future upgrades write `SOUL.upstream.md` beside it instead of overwriting your changes.
