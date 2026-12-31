# <img src="./docs/brand/orca-bots-icon.svg" width="36" height="36" align="absmiddle" alt="" /> orca-bots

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
| [`emilkowalski`](bots/emilkowalski/) | Emil Kowalski (`@emilkowalski`) | `design` | 23 (23 skills + 10 companion docs) | Yes | Design engineer & educator (`aiforui.dev`, `animations.dev`, Sonner, Vaul); purposeful UI motion, 60fps craft, and `emilkowalski/skills` v1.0.0 |
| [`karrisaarinen`](bots/karrisaarinen/) | Karri Saarinen (`@karrisaarinen`) | `design` | 0 (persona + Linear MCP hint) | Yes | Linear co-founder & CEO (ex-Airbnb DLS, Coinbase); product taste, scoping trade-offs, periodic design resets, and AI workbenches |
| [`kanekallaway`](bots/kanekallaway/) | Kane Kallaway (`@kanekallaway`) | `founders` | 15 (15 MIT skills + Orca adapter) | Yes | Content strategist & founder of Sandcastles AI / Wavy Labs; Triple Hook alignment, Metric Hierarchy, Content Minutes, and `sandcastles-ai/plugins` v1.0.10 |
| [`jennyhoyos`](bots/jennyhoyos/) | Jenny Hoyos (`@JennyHoyos`) | `founders` | 0 (persona + `yt-dlp` CLI hint) | Yes | YouTube Shorts creator & studio founder (12M+ subs); 1-second visual hooks, second-by-second retention forensics, 5th-grade scripts, and Shorts RPM / brand-bundle math |
| [`deepnight`](bots/deepnight/) | Sébastien Bénard (`@deepnightfr`) | `design` | 0 (persona + `git`/`gh`/`rg` CLI hints) | Yes | Indie game dev & Deepnight Games founder (ex-*Dead Cells* lead designer/dev, *Nuclear Blaze*, *Tenjutsu*, `LDtk`); smart-cheating 2D game feel, ruthless scope cutting, and hybrid level generation |
| [`sagihaviv`](bots/sagihaviv/) | Sagi Haviv (CGH) | `design` | 0 (persona + `logo-proof-critique` skill & vector CLI hints) | Yes | Partner at Chermayeff & Geismar & Haviv & SVA faculty; Identification vs. Communication, 3 objective trademark criteria, wordmark-first gating, and silhouette/slap-on testing |

Additional blueprints across `engineering`, `design`, and `founders` (e.g., first-principles founders such as Elon Musk) plug into the exact same directory layout and installer contract.

---

## Architecture & Physical Isolation

`orca-bots` separates **shareable blueprint state** from **private local runtime state**:

- **Managed by the blueprint (safe to update):** `SOUL.md`, `memory/public-facts.md`, public topic files (`memory/casebook.md`, `memory/voice.md`, `memory/genealogy-timeline.md`), thin Orca adapters in `skills/`, and SHA-pinned external skills fetched via `upstream.json`.
- **Owned exclusively by your local bot (never overwritten on upgrade):** `MEMORY.md` (seeded once from `MEMORY.seed.md` on fresh install), `bot.json`, `AGENTS.md`, `CLAUDE.md`, `memory/corrections.md`, local journals, and sync logs.
- **Conflict-safe `SOUL.md` upgrades:** `scripts/install.py` stores the SHA-256 hash of the installed `SOUL.md` in `.orca-bots-install.json`. If you customized `SOUL.md` locally, upgrades never overwrite it; they write `SOUL.upstream.md` beside it for manual merge.

---

## Installation

### Before You Install: Create the Empty Bot in Orca First

Orca registers bots through its UI or an accepted offer card. Writing files directly into `~/.orca/bots/<slug>` does **not** make a bot appear in Orca's sidebar, and creating a same-name bot afterward can cause Orca to create `<slug>-2` instead.

Create the empty bot first using whichever path fits your current session:

1. **In Orca UI (recommended, works from any session):** Click `+` (**New bot or group -> New bot**) in the Bots sidebar, enter the slug as the name (e.g. `mattpocockuk`, `poteto`, `emilkowalski`, or `karrisaarinen`), leave the identity/purpose box blank, pick your target computer (local or WSL) and agent/model, then click **Create**.
2. **Inside an existing bot chat only:** Run `orca bot create --offer --name <slug> --purpose "..."` and accept the creation card. Note that `orca bot create --offer` fails with `Run this from a bot's chat` in a regular workspace chat or terminal, and Orca has no silent CLI command to create bots.

When you create a blank bot in Orca UI (identity left empty), `scripts/install.py` automatically detects Orca's untouched starter `SOUL.md` and `MEMORY.md` on first install and replaces them cleanly without `--force-switch-slug` (while leaving `bot.json`, `AGENTS.md`, and `CLAUDE.md` untouched). If you filled in a custom identity/purpose or edited `SOUL.md`, `install.py` protects it: pass `--force-switch-slug`, review `SOUL.upstream.md`, and if you replace `SOUL.md` with `SOUL.upstream.md`, re-run once with `--skip-upstream` so `.orca-bots-install.json` records its SHA-256 for future upgrades.

### Option 1: Let Your AI Agent Install It (Recommended)

Copy and paste this prompt into Orca, Claude Code, Codex, Grok, Antigravity, or Cursor (replace `mattpocockuk` with `poteto`, `emilkowalski`, `karrisaarinen`, or another slug from `bots-index.json`):

```text
Install or safely upgrade the `mattpocockuk` persona bot from https://github.com/Adonis0123/orca-bots:
1. Clone https://github.com/Adonis0123/orca-bots.git into a temporary directory (e.g., `mktemp -d`) and run `python3 scripts/install.py --list` to verify the `mattpocockuk` blueprint.
2. Check whether `mattpocockuk` already exists in Orca (`orca bot list` and `~/.orca/bots/mattpocockuk`). If it does not exist yet, do NOT write `~/.orca/bots/mattpocockuk` before Orca creates it (or Orca may later create `mattpocockuk-2`). If you are running inside an existing bot chat, propose it with `orca bot create --offer --name mattpocockuk --purpose "Matt Pocock persona blueprint from orca-bots"`; otherwise (`orca bot create --offer` fails outside a bot chat), ask me to click `+ -> New bot` in Orca's Bots sidebar, name it `mattpocockuk`, leave the identity field blank, and confirm once created.
3. Run `python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run` first and show me the planned changes. For a brand-new blank Orca bot, `install.py` automatically detects Orca's untouched starter `SOUL.md` and `MEMORY.md` (`replaced-starter` / `seeded-over-starter`) with no `--force-switch-slug` needed. If `SOUL.md` already has custom text (such as a `--purpose` line) without `.orca-bots-install.json`, inspect it with me first: pass `--force-switch-slug` only after confirmation, and if I replace `SOUL.md` with `SOUL.upstream.md`, re-run once with `--skip-upstream` to record its SHA-256.
4. Run the install without `--dry-run`, leaving existing custom `MEMORY.md`, `bot.json`, `AGENTS.md`, `CLAUDE.md`, and `memory/corrections.md` untouched.
5. Verify `SOUL.md` and `memory/public-facts.md` exist in the target folder, print any `tools.json` manual setup notes without auto-executing commands, and remove the temporary clone when done.
6. (Optional) If I also ask to set the bot's avatar to their current X profile picture, read `x.handle` from `bots/mattpocockuk/sources.example.json`, fetch the latest avatar locally to a temp file, upload it via Orca's Edit bot avatar -> Upload flow (never commit images into `orca-bots`), and delete the temp file afterward.
```

Each blueprint also includes a dedicated guide at [`bots/mattpocockuk/INSTALL.md`](bots/mattpocockuk/INSTALL.md), [`bots/poteto/INSTALL.md`](bots/poteto/INSTALL.md), [`bots/emilkowalski/INSTALL.md`](bots/emilkowalski/INSTALL.md), [`bots/karrisaarinen/INSTALL.md`](bots/karrisaarinen/INSTALL.md), [`bots/kanekallaway/INSTALL.md`](bots/kanekallaway/INSTALL.md), [`bots/jennyhoyos/INSTALL.md`](bots/jennyhoyos/INSTALL.md), [`bots/deepnight/INSTALL.md`](bots/deepnight/INSTALL.md), and [`bots/sagihaviv/INSTALL.md`](bots/sagihaviv/INSTALL.md).

### Option 2: Zero-Dependency Python 3 Installer (Manual CLI)

Requires only Python 3.9+ (standard library only; `git` is optional and used for sparse-checkout when available, with automatic tarball fallback).

```bash
git clone https://github.com/Adonis0123/orca-bots.git
cd orca-bots

# List available personas
python3 scripts/install.py --list

# Preview changes without writing to disk
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --dry-run

# Install (or safely upgrade) a persona + its SHA-pinned upstream skills
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk
python3 scripts/install.py poteto --bot-home ~/.orca/bots/poteto
python3 scripts/install.py emilkowalski --bot-home ~/.orca/bots/emilkowalski
python3 scripts/install.py karrisaarinen --bot-home ~/.orca/bots/karrisaarinen
python3 scripts/install.py kanekallaway --bot-home ~/.orca/bots/kanekallaway
python3 scripts/install.py jennyhoyos --bot-home ~/.orca/bots/jennyhoyos
python3 scripts/install.py deepnight --bot-home ~/.orca/bots/deepnight
python3 scripts/install.py sagihaviv --bot-home ~/.orca/bots/sagihaviv

# Install persona files only (skip downloading external upstream skills)
python3 scripts/install.py mattpocockuk --bot-home ~/.orca/bots/mattpocockuk --skip-upstream
```

If you created a blank bot in Orca first (identity field left empty), `scripts/install.py` recognizes Orca's default starter `SOUL.md` and `MEMORY.md` automatically and installs cleanly with no extra flags. If you entered a custom identity/purpose when creating the bot, pass `--force-switch-slug`, compare `SOUL.md` with `SOUL.upstream.md`, and after replacing `SOUL.md` run `--skip-upstream` once so future upgrades track its SHA-256.

**Optional avatar:** Portraits and custom artwork are never committed to `orca-bots`. If you want the persona's current X profile picture on your local bot, read `x.handle` from `bots/<slug>/sources.example.json`, download it locally to a temporary file, upload it via Orca's **Edit bot avatar -> Upload**, and delete the temporary file.

### Option 3: Install the Persona Builder Skill (`create-persona-bot`)

This repository ships a reusable skill at [`skills/create-persona-bot/SKILL.md`](skills/create-persona-bot/SKILL.md) that encodes our end-to-end blueprint creation workflow (both a 30-minute Fast Trial mode and a 6-step High-Fidelity Benchmark pipeline with holdout blind evals).

Install it via the Skills CLI:

```bash
npx skills add Adonis0123/orca-bots --skill create-persona-bot
# Or from a local clone:
npx skills add ./path/to/orca-bots --skill create-persona-bot
```

Or paste this into your AI agent:

```text
Install the `create-persona-bot` skill from https://github.com/Adonis0123/orca-bots (`skills/create-persona-bot`) into my local skills directory (via `npx skills add Adonis0123/orca-bots --skill create-persona-bot` if available, or by copying `skills/create-persona-bot` from a temporary clone), then confirm `SKILL.md` and its `templates/` files are readable.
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
