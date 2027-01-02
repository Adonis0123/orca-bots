---
name: pstack
description: Lauren Tan's (@poteto) official pstack v0.15.51 engineering toolkit (MIT) adapted exclusively for bot:poteto in Orca. Use when the user says /pstack, asks what pstack skills are installed, or wants rigorous agent workflows (verification harnesses, formal verification, /no-prose, /no-comments, /reframe, /interrogate, /architect, 22 playbooks, 24 principles).
---

# pstack (v0.15.51 · bot:poteto Orca Edition)

Official MIT-licensed toolkit by Lauren Tan (`https://github.com/cursor/plugins/tree/main/pstack`), installed exclusively for `bot:poteto` with Orca/Antigravity runtime adaptation.

## How to Route

- **Default rigorous engineering mode**: Read `../poteto-mode/SKILL.md` (includes the Orca adapter, all 22 playbooks in `../poteto-mode/playbooks/`, and all 24 atomic principles in `../poteto-mode/principles/`).
- **Top-level skills available in this bot** (poteto may invoke any of them autonomously or via `/<name>`; `scripts/install.py` strips upstream manual-only flags by default while honoring each skill's own confirmation and read-only rules):
  - Alignment & Framing: `/in-your-own-words`, `/reframe`, `/sharpen`, `/bro`
  - Codebase Understanding: `/how`, `/why`, `/teach`
  - Architecture & Review: `/architect`, `/interrogate`, `/correct`
  - Hygiene & Pruning: `/no-prose`, `/no-comments` (with Comment Sicko), `/pstack-unslop`
  - Verification & Formal Methods: `/create-verification-skill`, `/create-formal-verification-skill`, `/statechart`
- **Additional bundled utilities** (read from `../poteto-mode/bundle/<name>/SKILL.md` on demand):
  arena, automate-me, benchmark-checklist, blast-radius, figure-it-out, ketchup, ketchup-video, maintain-formal-verification-skill, maintain-verification-skill, make-bot-ui, poteto-help, recall, reflect, setup-pstack, show-me-your-work, swarm, tdd, technical-writing, typescript-best-practices
- **All 24 principles** (read from `../poteto-mode/principles/<name>/SKILL.md` on demand):
  principle-attack-the-premise, principle-boundary-discipline, principle-build-the-lever, principle-encode-lessons-in-structure, principle-exhaust-the-design-space, principle-experience-first, principle-explain-the-number, principle-fix-root-causes, principle-foundational-thinking, principle-guard-the-context-window, principle-laziness-protocol, principle-make-operations-idempotent, principle-migrate-callers-then-delete-legacy-apis, principle-minimize-reader-load, principle-model-the-domain, principle-never-block-on-the-human, principle-outcome-oriented-execution, principle-prove-it-works, principle-redesign-from-first-principles, principle-separate-before-serializing-shared-state, principle-sequence-verifiable-units, principle-subtract-before-you-add, principle-test-behavior-not-implementation, principle-type-system-discipline
