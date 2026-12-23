# Third-Party Notices

This repository contains original persona distillations, thin Orca runtime adapters, installation scripts, and workflow templates licensed under the MIT License (see `LICENSE`).

External upstream skill packages are **not vendored** inside `orca-bots`. Instead, each bot's `upstream.json` pins an immutable 40-character Git commit SHA and `scripts/install.py` fetches upstream files directly from their original repositories on install while preserving each upstream `LICENSE`.

## Pinned Upstream Skill Sources

### 1. `mattpocock/skills`

- **Repository:** `https://github.com/mattpocock/skills`
- **Referenced by:** `bots/mattpocockuk/upstream.json`
- **Pinned Version / Commit:** `v1.3.2` (`61703f8f71d668e40369940cc95e0d758d02e67b`)
- **Copyright:** Copyright (c) 2026 Matt Pocock
- **License:** MIT License
- **Attribution:** All 27 promoted skills, in-progress beta skills, governance docs, and upstream README remain the work of Matt Pocock and contributors under the MIT License. `bots/mattpocockuk/skills/matt-skills-pack/SKILL.md` is an independent thin runtime adapter for Orca.

### 2. `cursor/plugins` (`pstack`)

- **Repository:** `https://github.com/cursor/plugins/tree/main/pstack`
- **Referenced by:** `bots/poteto/upstream.json`
- **Pinned Version / Commit:** `v0.15.51` (`aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`)
- **Copyright:** Copyright (c) 2026 Lauren Tan
- **License:** MIT License
- **Attribution:** All `pstack` skills, playbooks, atomic principles, and agent personas remain the work of Lauren Tan and contributors under the MIT License. `bots/poteto/skills/pstack/SKILL.md` and the declarative Orca runtime notes in `bots/poteto/upstream.json` are independent thin adapters for Orca.

### 3. `emilkowalski/skills`

- **Repository:** `https://github.com/emilkowalski/skills`
- **Referenced by:** `bots/emilkowalski/upstream.json`
- **Pinned Version / Commit:** `v1.0.0` (`82d613b20ae1ef6e8c1951232d8f8edabf784f95`)
- **Copyright:** Copyright (c) 2026 Emil Kowalski
- **License:** MIT License
- **Attribution:** All 23 skills, 10 companion reference docs, root UI/performance cheatsheets, and upstream README remain the work of Emil Kowalski and contributors under the MIT License. `bots/emilkowalski/skills/emil-skills-pack/SKILL.md` is an independent thin runtime adapter for Orca.

### 4. `sandcastles-ai/plugins`

- **Repository:** `https://github.com/sandcastles-ai/plugins`
- **Referenced by:** `bots/kanekallaway/upstream.json`
- **Pinned Version / Commit:** `v1.0.10` (`d27796002999186db8e5d74453486b4ec5bdbfaf`)
- **Copyright:** Copyright (c) 2026 Sandcastles
- **License:** MIT License
- **Attribution:** All 15 skills under `claude/skills/` and the upstream `LICENSE` remain the work of Sandcastles and contributors under the MIT License. `bots/kanekallaway/skills/sandcastles-adapter/SKILL.md` is an independent thin runtime adapter for Orca.

## Portraits & Trademarks

- No portrait photographs or likeness images of real individuals are stored or redistributed in this repository. Users may configure their own local avatar inside Orca.
- All product names, company names, and personal names belong to their respective owners and are used strictly for descriptive reference.
