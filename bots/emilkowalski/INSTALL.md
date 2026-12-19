# Installing `emilkowalski` (Emil Kowalski Persona Blueprint)

Unofficial community persona blueprint based strictly on public work through December 2026. Not created or endorsed by Emil Kowalski.

## 1. Let Your AI Agent Install It (Recommended)

Paste this prompt directly into Orca, Claude Code, Codex, Grok, Antigravity, or Cursor (no placeholders to edit):

```text
Install or safely upgrade the `emilkowalski` persona blueprint from https://github.com/Adonis0123/orca-bots into `~/.orca/bots/emilkowalski`:
1. Clone https://github.com/Adonis0123/orca-bots.git into a temporary directory (e.g., `mktemp -d`).
2. Check `orca bot list` and `~/.orca/bots/emilkowalski`. If the `emilkowalski` bot does not exist yet in Orca, do NOT write `~/.orca/bots/emilkowalski` first (or Orca may later create `emilkowalski-2`). Inside an existing bot chat, propose it with `orca bot create --offer --name emilkowalski --purpose "Emil Kowalski persona blueprint from orca-bots"`; in a regular workspace chat or terminal (`orca bot create --offer` fails outside a bot chat), ask me to click `+ -> New bot` in Orca's Bots sidebar, name it `emilkowalski`, leave the identity field blank, and confirm before proceeding.
3. Run `python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski --dry-run` first and review the planned changes with me. For a blank Orca bot (identity left empty), `install.py` automatically detects Orca's untouched starter `SOUL.md` and `MEMORY.md` (`replaced-starter` / `seeded-over-starter`) with no `--force-switch-slug` needed. If `SOUL.md` already has custom text (such as a `--purpose` line) without `.orca-bots-install.json`, inspect it first: only pass `--force-switch-slug` after confirming with me, and if I replace `SOUL.md` with `SOUL.upstream.md`, re-run once with `--skip-upstream` to record its SHA-256.
4. Run `python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski` to install `SOUL.md`, `memory/public-facts.md`, topic memory files, the thin `emil-skills-pack` Orca adapter, and SHA-pinned `emilkowalski/skills` v1.0.0 (MIT, 23 skills, 10 companion docs, and 2 root cheatsheets).
5. Never overwrite existing custom `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, or `memory/corrections.md`. Print the `tools.json` CLI guidance without executing any extra setup commands automatically, verify `SOUL.md` and `memory/public-facts.md` exist, and remove the temporary clone.
6. (Optional) If I ask to use their current X profile picture, read `x.handle` (`emilkowalski`) from `bots/emilkowalski/sources.example.json`, fetch the latest avatar to a local temp file, upload it via Orca's Edit bot avatar -> Upload flow (never commit images into `orca-bots`), and delete the temp file afterward.
```

## 2. Manual CLI Install

First create an empty `emilkowalski` bot in Orca (`+ -> New bot` in the Bots sidebar, leave the identity field blank), then run:

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# Preview changes first
python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski --dry-run

# Install persona + SHA-pinned emilkowalski/skills v1.0.0 (MIT)
python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski

# Or install persona + thin Orca adapter only (skip downloading upstream skills)
python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski --skip-upstream
```

If you left the identity field blank when creating the bot in Orca, `scripts/install.py` automatically replaces Orca's untouched starter `SOUL.md` and `MEMORY.md` without needing `--force-switch-slug`. If you entered a custom identity/purpose, pass `--force-switch-slug`, compare `SOUL.md` with `SOUL.upstream.md`, and after replacing `SOUL.md` re-run once with `--skip-upstream` so future upgrades track its SHA-256.

## 3. Avatar Setup

No portrait photo is bundled in this repository to respect likeness and copyright boundaries. After creating the bot in Orca, either pick a local icon in Orca's bot settings, or fetch the latest profile picture locally from the `x.handle` (`@emilkowalski`) recorded in `bots/emilkowalski/sources.example.json`, upload it via **Edit bot avatar -> Upload**, and delete the temporary download (never commit portrait images to `orca-bots`).

## 4. Safe Upgrades

- `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, and `memory/corrections.md` are never overwritten by upgrades.
- If you edit `SOUL.md` locally, future upgrades write `SOUL.upstream.md` beside it instead of overwriting your changes.
