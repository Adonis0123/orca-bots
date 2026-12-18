# orca-bots

English | [简体中文](README.zh-CN.md)

Open-source, clean-room **persona bot blueprints** for Orca and compatible multi-agent IDEs. Each blueprint pairs a primary-source distilled persona (`SOUL.md` + `memory/`) with SHA-pinned upstream skills (`upstream.json`), a declarative zero-secret toolbox (`tools.json`), and a reusable monitoring template (`sources.example.json`).

> **Disclaimer (Please Read First)**
> - **Unofficial & unaffiliated:** Every persona blueprint in this repository is an independent, community-maintained distillation. None of these bots are created, reviewed, endorsed by, or affiliated with the featured individuals or their employers.
> - **Public sources only:** All facts, mental models, and voice anchors are compiled strictly from publicly available material (open-source repositories, public talks, articles, podcasts, and public posts). Outputs are AI simulations and do **not** represent the real person's views, advice, or private positions.
> - **No portrait redistribution:** This repository intentionally excludes photographs or likeness images of real people. Set your own local avatar inside Orca if desired.
> - **Rapid takedown / opt-out:** If you are a featured individual or rights holder and would like a blueprint removed or modified, please open a GitHub issue titled `Takedown Request: <slug>` (or contact the repository maintainer) for prompt removal.

---

## Available Personas

Blueprints are indexed in `bots-index.json` across extensible domains (`engineering`, `design`, `founders`):

| Slug | Persona | Category | Upstream Skills | Toolbox | Summary |
| --- | --- | --- | ---: | :---: | --- |
| [`mattpocockuk`](bots/mattpocockuk/) | Matt Pocock (`@mattpocockuk`) | `engineering` | 36 (27 promoted + 9 beta) | Yes | TypeScript & AI coding educator; Software Factory brakes, deep grey-box modules, and `mattpocock/skills` v1.3.2 |
| [`poteto`](bots/poteto/) | Lauren Tan (`@poteto`) | `engineering` | 60 (17 slash + 24 principles + 19 bundle) | Yes | Principal Engineer; inverted-pyramid determinism, codebase gardening, and `cursor/plugins/pstack` v0.15.51 |

Future blueprints in `design` (e.g., UI/interaction craft leaders) and `founders` (e.g., first-principles founders such as Elon Musk) plug into the exact same directory layout and installer contract.

---

## Architecture & Physical Isolation

`orca-bots` separates **shareable blueprint state** from **private local runtime state**:

- **Managed by the blueprint (safe to update):** `SOUL.md`, `memory/public-facts.md`, public topic files (`memory/casebook.md`, `memory/voice.md`, `memory/genealogy-timeline.md`), thin Orca adapters in `skills/`, and SHA-pinned external skills fetched via `upstream.json`.
- **Owned exclusively by your local bot (never overwritten on upgrade):** `MEMORY.md` (seeded once from `MEMORY.seed.md` on fresh install), `bot.json`, `AGENTS.md`, `CLAUDE.md`, `memory/corrections.md`, local journals, and sync logs.
- **Conflict-safe `SOUL.md` upgrades:** `scripts/install.py` stores the SHA-256 hash of the installed `SOUL.md` in `.orca-bots-install.json`. If you customized `SOUL.md` locally, upgrades never overwrite it; they write `SOUL.upstream.md` beside it for manual merge.

---

## Installation

### Option 1: Zero-Dependency Python 3 Installer (Recommended)

Requires only Python 3.9+ (standard library only; `git` is optional and used for sparse-checkout when available, with automatic tarball fallback).

```bash
# List available personas
python3 scripts/install.py --list

# Preview changes without writing to disk
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run

# Install (or safely upgrade) a persona + its SHA-pinned upstream skills
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto

# Install persona files only (skip downloading external upstream skills)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --skip-upstream
```

### Option 2: Copy-Paste Prompt for Any Orca Bot

Open `bots/<slug>/INSTALL.md` (for example [`bots/mattpocockuk/INSTALL.md`](bots/mattpocockuk/INSTALL.md) or [`bots/poteto/INSTALL.md`](bots/poteto/INSTALL.md)) and paste the installation prompt into an Orca session or coding agent.

### Option 3: Install the Persona Builder Skill (`create-persona-bot`)

This repository ships a reusable skill at [`skills/create-persona-bot/SKILL.md`](skills/create-persona-bot/SKILL.md) that encodes our end-to-end blueprint creation workflow (both a 30-minute Fast Trial mode and a 6-step High-Fidelity Benchmark pipeline with holdout blind evals).

Install it with the Skills CLI once you have the repository URL or local clone:

```bash
npx skills add <owner>/orca-bots --skill create-persona-bot
# Or from a local clone:
npx skills add ./path/to/orca-bots --skill create-persona-bot
```

---

## Toolbox Security Boundaries

Every bot may declare companion tools in `tools.json` (`schemaVersion: 1`, `mcpHttp`, `cliHints`), governed by strict security rules enforced in CI:

1. **Zero secrets in blueprints:** No API keys, no `Bearer` auth tokens, no query-string credentials, and no private host URLs or ports (`localhost` / `127.0.0.1`).
2. **Zero silent command execution:** `scripts/install.py` never executes shell commands declared in `tools.json` and never auto-registers remote MCP endpoints. It only prints human-readable guidance (such as `orca bot tools add` or optional CLI check commands) for you to review and run yourself.
3. **Immutable upstream pinning:** External skill repositories in `upstream.json` must pin a full 40-character hex commit SHA and preserve the upstream `LICENSE`. Third-party skill packs are never vendored wholesale into this repository.

---

## Contributing a New Persona Bot

1. Follow [`skills/create-persona-bot/SKILL.md`](skills/create-persona-bot/SKILL.md) and its templates under [`skills/create-persona-bot/templates/`](skills/create-persona-bot/templates/).
2. Put your blueprint under `bots/<slug>/` with `SOUL.md`, `MEMORY.seed.md`, `memory/public-facts.md`, `upstream.json`, `tools.json`, `sources.example.json`, and `INSTALL.md` (plus any thin original adapters under `skills/`).
3. Register the bot in `bots-index.json` with a valid category (`engineering`, `design`, or `founders`).
4. If syncing updates from an existing local bot directory, use the strict whitelist exporter:
   ```bash
   python3 scripts/export_public.py --bot <slug> --bot-home ~/.orca/bots/<slug> --repo-root . --dry-run
   ```
5. Run both deterministic gates locally before opening a PR:
   ```bash
   python3 scripts/check_hygiene.py
   python3 -m unittest discover -s tests -p 'test_*.py' -v
   ```

See `LICENSE` and `THIRD-PARTY-NOTICES.md` for licensing and upstream attributions.
