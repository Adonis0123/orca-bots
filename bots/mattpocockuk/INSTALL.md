# Installing `mattpocockuk` (Matt Pocock Persona Blueprint)

Unofficial community persona blueprint based strictly on public work through December 2026. Not created or endorsed by Matt Pocock.

## 1. CLI Install (Recommended)

From the root of `orca-bots`:

```bash
# Preview changes first
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run

# Install persona + SHA-pinned mattpocock/skills v1.3.2 (MIT)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk

# Or install persona + thin Orca adapter only (skip downloading upstream skills)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --skip-upstream
```

## 2. Avatar Setup

No portrait photo is bundled in this repository to respect likeness and copyright boundaries. After creating the bot in Orca, pick any local avatar image or icon directly in Orca's bot settings.

## 3. Safe Upgrades

- `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, and `memory/corrections.md` are never overwritten by upgrades.
- If you edit `SOUL.md` locally, future upgrades write `SOUL.upstream.md` beside it instead of overwriting your changes.

## 4. Copy-Paste Prompt for Any Orca Bot

Paste the following prompt into an Orca chat (replace `<repo-path>` with your local clone of `orca-bots` and `<bot-home>` with your target bot directory, typically `~/.orca/bots/mattpocockuk`):

```text
Install or safely upgrade the `mattpocockuk` persona blueprint from `<repo-path>` into `<bot-home>`:
1. Run `python3 <repo-path>/scripts/install.py mattpocockuk --bot-home <bot-home> --dry-run` first and review the planned changes.
2. Run `python3 <repo-path>/scripts/install.py mattpocockuk --bot-home <bot-home>` to install `SOUL.md`, `memory/public-facts.md`, topic memory files, the thin `matt-skills-pack` Orca adapter, and SHA-pinned `mattpocock/skills` v1.3.2 (MIT).
3. Never overwrite existing `MEMORY.md`, `bot.json`, `AGENTS.md`, or `CLAUDE.md`. If `SOUL.upstream.md` is created, show me the diff before merging.
4. Print the `tools.json` CLI guidance without executing any extra setup commands automatically.
```
