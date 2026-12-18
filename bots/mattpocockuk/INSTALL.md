# Installing `mattpocockuk` (Matt Pocock Persona Blueprint)

Unofficial community persona blueprint based strictly on public work through December 2026. Not created or endorsed by Matt Pocock.

## 1. Let Your AI Agent Install It (Recommended)

Paste this prompt directly into Orca, Claude Code, Codex, Grok, Antigravity, or Cursor (no placeholders to edit):

```text
Install or safely upgrade the `mattpocockuk` persona blueprint from https://github.com/Adonis0123/orca-bots into `~/.orca/bots/mattpocockuk`:
1. Clone https://github.com/Adonis0123/orca-bots.git into a temporary directory (e.g., `mktemp -d`).
2. If I am in Orca and the `mattpocockuk` bot does not exist yet, help me create it first (for example via `orca bot create --offer --name mattpocockuk --purpose "Matt Pocock persona blueprint from orca-bots"`) or confirm the target directory before writing.
3. Run `python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run` first and review the planned changes with me. If `install.py` warns that a `SOUL.md` already exists without `.orca-bots-install.json`, inspect it first: only re-run with `--force-switch-slug` after confirming whether it is Orca's blank starter template (then replace `SOUL.md` with `SOUL.upstream.md`) or my custom edits (never overwrite custom edits; show me the diff).
4. Run `python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk` to install `SOUL.md`, `memory/public-facts.md`, topic memory files, the thin `matt-skills-pack` Orca adapter, and SHA-pinned `mattpocock/skills` v1.3.2 (MIT).
5. Never overwrite existing `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, or `memory/corrections.md`. Print the `tools.json` CLI guidance without executing any extra setup commands automatically, verify `SOUL.md` and `memory/public-facts.md` exist, and remove the temporary clone.
```

## 2. Manual CLI Install

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# Preview changes first
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run

# Install persona + SHA-pinned mattpocock/skills v1.3.2 (MIT)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk

# Or install persona + thin Orca adapter only (skip downloading upstream skills)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --skip-upstream
```

If you created a brand-new `mattpocockuk` bot in Orca first, pass `--force-switch-slug` on the first run, then compare `SOUL.md` with `SOUL.upstream.md`.

## 3. Avatar Setup

No portrait photo is bundled in this repository to respect likeness and copyright boundaries. After creating the bot in Orca, pick any local avatar image or icon directly in Orca's bot settings.

## 4. Safe Upgrades

- `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, and `memory/corrections.md` are never overwritten by upgrades.
- If you edit `SOUL.md` locally, future upgrades write `SOUL.upstream.md` beside it instead of overwriting your changes.
