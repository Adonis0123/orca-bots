---
name: matt-skills-pack
description: Runtime adapter, upstream provenance, governance docs, and beta skills index for Matt Pocock's official mattpocock/skills (v1.3.2, MIT) installed exclusively for bot:mattpocockuk in Orca. Read when routing into beta/in-progress skills (such as software-factory, setup-ts-deep-modules, writing-beats/fragments/shape, perfect-docs, ea, loop-me, claude-handoff) or when adapting Claude Code Skill-tool steps to Orca workers.
---

# Matt Pocock Skills Pack (Orca Edition)

- **Upstream repository:** `https://github.com/mattpocock/skills`
- **Pinned version / commit:** `v1.3.2` (`558baad362af`)
- **License:** MIT (full text in `LICENSE`)
- **Scope:** Installed exclusively in `bot:mattpocockuk`'s own `skills/` directory; global shared skills are untouched.

## What Is Installed

### 1. Official Promoted Set (27 top-level skills, exact parity with `.claude-plugin/plugin.json`)
- **Engineering (20):** `ask-matt`, `code-review`, `codebase-design`, `diagnosing-bugs`, `domain-modeling`, `grill-with-docs`, `implement`, `implement-spec`, `improve-codebase-architecture`, `pr`, `prototype`, `research`, `retro`, `setup-matt-pocock-skills`, `tdd`, `to-spec`, `to-tickets`, `triage`, `wayfinder`, `wizard`.
- **Productivity (7):** `grill-me`, `grilling`, `handoff`, `teach`, `to-questionnaire`, `wait-what`, `writing-for-agents`.

Start from `ask-matt/SKILL.md` whenever you need to pick the right flow (`idea -> ship`, on-ramps, phase boundaries, standalone tools).

### 2. Official Beta / In-Progress Skills (bundled on-demand under `beta-skills/`)
Kept out of top-level promoted discovery to match upstream `AGENTS.md` discipline, but ready to read on demand:
- `beta-skills/software-factory/SKILL.md` (plus `EXAMPLE-TASKS.md`, `GIT-HOSTS.md`, `OBSERVABILITY-PLATFORMS.md`, `RUNNERS.md`, `TICKET-TRACKERS.md`)
- `beta-skills/setup-ts-deep-modules/SKILL.md`
- `beta-skills/writing-beats/SKILL.md`, `beta-skills/writing-fragments/SKILL.md`, `beta-skills/writing-shape/SKILL.md`
- `beta-skills/perfect-docs/SKILL.md`
- `beta-skills/ea/SKILL.md`
- `beta-skills/loop-me/SKILL.md`
- `beta-skills/claude-handoff/SKILL.md`

### 3. Upstream Governance & Glossary (`governance/`)
- `governance/SCOPE.md` and `governance/out-of-scope/*.md`: Matt's exact scope bar and rejected concepts.
- `governance/GLOSSARY.md`: canonical domain vocabulary for the skill suite.

## Orca Runtime Adaptation Rules

1. **No `Skill` tool in Antigravity / Codex / Orca hosts:** Whenever a wrapper skill (such as `grill-me` or `grill-with-docs`) instructs `Call the Skill tool with "grilling"` or `"domain-modeling"`, directly read the sibling `../<skill-name>/SKILL.md` file in this `skills/` folder and follow it.
2. **Never clone repos or edit code inside your bot home:** For repository-scoped flows (`grill-with-docs` editing repo files, `implement`, `implement-spec`, `tdd`, `improve-codebase-architecture`, `prototype`), start or message an Orca worker in a project worktree (`orca orchestration worker-start ...`) and point the worker at the relevant skill workflow rather than writing code in your home directory.
3. **Interactive grilling in Orca chat:** Follow `grilling/SKILL.md` in plain text rounds (open-ended decision tree, recommended answer per question). Do not substitute multiple-choice picker widgets unless the owner explicitly asks for an Orca Needs-you decision card.
4. **Punctuation rule:** Keep upstream prose discipline: no em-dashes (U+2014).
5. **Autonomous skill invocation (manual-only flags stripped by default):** `scripts/install.py` strips upstream manual-only flags (`disable-model-invocation: true` in `SKILL.md` frontmatter and `allow_implicit_invocation: false` in `agents/openai.yaml`) by default, so Matt decides when to invoke any promoted skill without waiting for a slash command while still honoring each skill's own confirmation and read-only rules. `beta-skills/` remain nested on-demand rather than top-level promoted.
