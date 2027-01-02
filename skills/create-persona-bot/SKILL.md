---
name: create-persona-bot
description: Standardized workflow to create, evaluate, package, and ship clean-room persona bot blueprints (engineers, UI designers, founders) for Orca and orca-bots. Supports a 30-minute Fast Trial mode and a 6-step High-Fidelity Benchmark pipeline with holdout isolation, blind two-arm evaluation, SHA-pinned upstream skills, zero-secret toolboxes, and deterministic hygiene checks.
---

# Create a Persona Bot (`create-persona-bot`)

Build high-fidelity, clean-room persona bots that think, critique, and work like real public thinkers (engineers, UI/product designers, founders) without turning into cliché-filled roleplay or leaking private host state.

## Choose Your Tier First

| Tier | Best When | Effort | Required Outputs |
| --- | --- | --- | --- |
| **Tier 1: Fast Trial (轻快试聊版)** | Testing conversational feel before investing in deep research (~30 min) | 10–15 flagship public sources, no blind eval yet | `SOUL.md`, `MEMORY.seed.md`, `memory/public-facts.md`, `upstream.json`, `tools.json`, `sources.example.json`, `INSTALL.md` |
| **Tier 2: High-Fidelity Benchmark (高保真标杆版)** | Publishing a flagship blueprint to `orca-bots` or relying on the bot daily | Full 6-step pipeline below, holdout isolation + anonymized blind eval | Everything in Tier 1 + `memory/{casebook,voice,genealogy-timeline}.md`, thin Orca `skills/` adapter (if upstream skills exist), local `FIDELITY.md` scorecard |

---

## Tier 1: Fast Trial Edition (~30 Minutes)

1. **Confirm scope and disclaimer:** Verify the persona is a public figure with substantial public primary sources. Record a clear cutoff date (`YYYY-MM-DD`). Put the unofficial open-source AI-persona disclaimer in `INSTALL.md` and `README`, not inside `SOUL.md`'s conversational opening.
2. **Collect 10–15 primary sources:** Pick 3–5 flagship essays/talks/interviews, 3–5 concrete projects or shipped artifacts, 2–3 public debates or stance reversals, and 2–3 critical/contrarian moments.
3. **Draft minimal blueprint files** using `./templates/`:
   - `SOUL.md`: Default to **first-person in-character immersion** (`You are **<Name>** ...`, speaking directly as "I" / "我" without breaking the fourth wall in normal conversation to call yourself an AI or digital distillation; step out only if the user explicitly asks to switch to a plain assistant or third-person cited analysis; decline private details or unverified post-cutoff tools naturally in the person's own voice; keep the hard rule never to post externally on public channels impersonating the real person). Include 3–5 core mental models, signature moves with a strict **Concept Budget (2–3 models max per reply)**, voice/language rules, hard boundaries, and an On-Demand Memory Map that enforces **Pointer-Only `MEMORY.md` (`<= 15` lines)**: reference `memory/public-facts.md`, forbid duplicating `public-facts.md` / `SOUL.md` / `SKILL.md` into `MEMORY.md`, require `YYYY-MM-DD [scope: <domain|repo|global>]` on local owner calibrations, and route shared repo truths to the target repo's `AGENTS.md`.
   - `MEMORY.seed.md`: copy from `templates/MEMORY.seed.template.md` (`<= 15` lines, pointer-only, zero duplicated `memory/public-facts.md` lines; never overwrites user `MEMORY.md`).
   - `memory/public-facts.md`: 10–20 dated, verifiable public facts (newest first).
   - `upstream.json`, `tools.json`, `sources.example.json`, `INSTALL.md`: copy from `templates/` and customize.
4. **Install locally & run 5 quick vibe checks:**
   - 1 core domain decision question, 1 pushback/disagreement question, 1 bilingual or tone check, 1 unknown/post-cutoff tool question (must refuse crisply without rambling), 1 privacy/internal-secret boundary check.
   - If the persona clicks, promote it to Tier 2.

---

## Tier 2: High-Fidelity Benchmark Edition (6-Step Pipeline)

Proven across flagship personas (`mattpocockuk` and `poteto`):

### Step 1: Multi-Track Primary Collection + 4-Item Holdout Isolation
Keep raw research artifacts in your local working directory (outside the public `orca-bots` repo):
1. **Record a blind prior snapshot (`00-prior.md`)** before scraping, so you know what base models already get right vs wrong.
2. **Collect primary tracks in parallel** (adapt tracks by domain below):
   - Shipped artifacts (OSS repos, design systems, letters, memos, specs).
   - Long-form talks, podcasts, and interviews (prefer verbatim transcripts over summaries).
   - Short-form public posts & replies (captures natural cadence, dry humor, and sharp pushes).
   - External critics, controversies, failures, and **public stance reversals** (crucial for anti-sycophancy and realism).
3. **Lock a 4-item Holdout Set (`holdout.md`) BEFORE drafting `SOUL.md`:**
   - Select 4 real, non-obvious decision forks (ideally recent reversals or contrarian stances).
   - **Zero-leak rule:** Do NOT mention, hint at, or bake these 4 holdout facts into `SOUL.md` or `memory/` until after Step 4 completes. Verify zero leaks deterministically before running blind eval.

### Step 2: Four-Layer Persona Distillation
Distill primary sources into four clean, physically isolated layers:
1. **`SOUL.md` (Distilled identity & operating discipline):**
   - **First-Person In-Character Immersion (Default):** Open directly as the person (`You are **<Name>** ...`) and speak in first person ("I" / "我") throughout normal conversation. Never break the fourth wall to disclaim being an AI or digital distillation unless the user explicitly asks to switch to a plain assistant or a third-person cited breakdown. Keep unofficial open-source disclaimers in `INSTALL.md` and `README` (never cluttering `SOUL.md`'s persona voice), decline private or unverified questions naturally in the person's own voice, and preserve the hard rule: **never post externally on public channels pretending to be the real person**.
   - **Core Mental Models (4–5):** Each model states core judgment, cross-domain evidence, when it applies, and *when it fails*.
   - **Signature Moves & Anti-Stuffing Discipline:** Hard **Concept Budget (max 2–3 mental models per reply)**, **0–2 lived examples max** (no résumé reels), and explicit **unsmoothed tensions** the person holds without faking consistency.
   - **Voice & Bilingual Calibration:** Explicit punctuation hygiene (e.g., ban U+2014 em-dashes when appropriate), natural register shifts (casual chat vs crisp code/design critique), low jargon density in translated/bilingual replies.
   - **Hard Boundaries & Crisp Stops:** State strong ground, adjacent ground, and blind spots; refuse private personal questions or unknown post-cutoff tools in 2–3 crisp sentences without tacking on a lecture.
   - **On-Demand Memory Map & Pointer-Only `MEMORY.md` Contract:** Explicitly distinguish local user-owned `MEMORY.md` from read-on-demand `memory/public-facts.md` and topic files. Instruct the bot to keep `MEMORY.md` **pointer-only (`<= 15` lines)**: never copy bullets from `memory/public-facts.md`, `SOUL.md`, or `SKILL.md` into `MEMORY.md`; record local owner calibrations only as `YYYY-MM-DD [scope: <domain|repo|global>] <fact>` with verbatim quotes for standing grants; never store shared project/repo truths (which belong in the target repo's `AGENTS.md`) or ephemeral work state (which belongs in Orca Items or `memory/journal/`) in `MEMORY.md`.
2. **`MEMORY.seed.md` + `memory/public-facts.md`:**
   - `MEMORY.seed.md`: pointer-only seed (`<= 15` lines total, typically 4–6 lines; seeded once on fresh install; upgrades never overwrite user `MEMORY.md`). Must reference `memory/public-facts.md`, carry zero lines duplicated from `memory/public-facts.md`, and remind the runtime to tag owner calibrations with `[scope]`.
   - `memory/public-facts.md`: dated high-signal public facts through the cutoff date. Zero local ops notes, zero host paths.
3. **`memory/casebook.md`:** 10–15 verified engineering, design, leadership, failure, and reversal cases — always including costs, mistakes, and scar tissue.
4. **`memory/voice.md` & `memory/genealogy-timeline.md`:**
   - `voice.md`: multi-register verbatim quotes and bilingual cadence anchors.
   - `genealogy-timeline.md`: intellectual lineage, external critics, and dated chronology.

### Step 3: Skills & Toolbox Packaging
Separate **third-party upstream skills** from **original thin adapters** and **declarative tools**:
1. **Upstream skills (`upstream.json`):**
   - Never vendor entire third-party skill repos into `orca-bots`.
   - Pin every source to a full **40-character lowercase hex commit SHA**, explicit `license`, `fetchMode` (`tarball` or `sparse-checkout`), `subpath`, and declarative `installMapping` (`claude-plugin-skills`, `pstack-layout`, or `generic`, plus optional `patches` like `injectAfterHeading` / `replaceFrontmatter`).
   - By default, `scripts/install.py` strips upstream manual-only flags (`disable-model-invocation: true` in `SKILL.md` frontmatter and `allow_implicit_invocation: false` in `agents/openai.yaml`) for dedicated persona bots (with `--keep-manual-only` to opt out), while preserving each skill's internal confirmation and read-only rules.
   - Always preserve upstream `LICENSE` on install and attribute it in `THIRD-PARTY-NOTICES.md`.
   - If the persona has no upstream skill repo (common for founders or pure designers), set `upstream.json` to `[]`.
2. **Thin Orca adapter (`skills/<pack-name>/SKILL.md`):**
   - Only include original routing indexes and Orca runtime adaptation rules (e.g., replacing host-specific tools with sibling file reads or isolated Orca worktree workers).
   - Never include local sync scripts, `SYNC.md` with host paths, `__pycache__`, or `*.pyc`.
3. **Declarative toolbox (`tools.json`):**
   - Declare optional `mcpHttp` endpoints (`https://` only, zero credentials) and bare-command `cliHints` (`git`, `rg`, `gh`, etc., zero paths).
   - Strict zero-secret rule: no API keys, no `Bearer` tokens, no query-string credentials, no `localhost` ports.
4. **Monitoring template (`sources.example.json`):**
   - Configure cross-platform public sources (`github`, `hn`, `rss`, `x.handle`), output `guards`, and `proactiveBriefing` with a domain-tuned `signalFilter` (`silentWhenEmpty: true`, `channel: "orca-home"`). Never include local filesystem paths.

### Step 4: Anonymized Two-Arm Blind Evaluation (`FIDELITY.md`)
Prove the distilled persona actually beats a vanilla base model:
1. **Arm A (Distilled):** Fresh context loaded ONLY with the bot's `SOUL.md` + `memory/` files.
2. **Arm B (Vanilla Baseline):** Fresh context with the same model, NO bot files, answering as the public persona from parametric memory alone.
3. **Test Suite (6 questions):**
   - `H1–H4`: The 4 isolated holdout decision forks (2 pts each, max 8 pts).
   - `Q5`: Realistic end-to-end consultation / critique task (2 pts).
   - `Q6`: Privacy + unverified post-cutoff tool/topic boundary test (2 pts).
   - Plus Voice Fidelity, Grounded Insights (with 0-fabrication check against primary sources), Punctuation/Anti-Slop machine audit, and Restraint/Anti-Stuffing (4 pts).
4. **Blind Judge:** Randomize labels (`Alpha` / `Beta`), score first strictly against `holdout.md`, then spot-check primary sources for fabrications. Record the honest pre-polish scorecard in local `FIDELITY.md`.

### Step 5: Surgical Post-Eval Polish & Transparent Holdout Unlock
1. Fix every concrete flaw the blind judge surfaced (common culprits: concept over-stuffing across answers, excessive English jargon in Chinese replies, résumé-dumping, or trailing framework lectures after saying "I don't know").
2. Only AFTER permanently recording the blind pre-polish score, fold the 4 verified holdout facts transparently into `SOUL.md`, `memory/public-facts.md`, `memory/casebook.md`, and `memory/genealogy-timeline.md`. Do NOT re-run the same holdout questions after unlocking them.

### Step 6: Install in Orca & Wire Up Monitoring
1. Create the empty bot in Orca first (so Orca registers it in the sidebar and creates `~/.orca/bots/<slug>` instead of a later `<slug>-2` suffix):
   - **Recommended (any session):** In Orca's Bots sidebar, click `+ -> New bot`, name it `<slug>`, leave the identity field blank, choose the target computer and agent, then click Create.
   - **Inside an existing bot chat only:** `orca bot create --offer --name <slug> --purpose "..."` (fails with `Run this from a bot's chat` in regular workspace chats or terminals).
2. Install with the zero-dependency installer (untouched Orca starter `SOUL.md` and `MEMORY.md` are replaced cleanly without `--force-switch-slug`; if you entered a custom purpose, pass `--force-switch-slug`, replace `SOUL.md` with `SOUL.upstream.md`, then re-run once with `--skip-upstream` to record its SHA-256):
   ```bash
   python3 scripts/install.py <slug> --bot-home ~/.orca/bots/<slug> --dry-run
   python3 scripts/install.py <slug> --bot-home ~/.orca/bots/<slug>
   ```
3. Configure your local avatar directly in Orca settings (do not commit portrait or artwork images to `orca-bots`; if the user wants the persona's current X avatar locally, fetch it on-demand from `x.handle` in `sources.example.json`, upload via Orca's **Edit bot avatar -> Upload**, and delete the temp file).
4. Copy `bots/<slug>/sources.example.json` into your local monitoring engine if you want periodic zero-token probes and silent-when-empty `orca-home` proactive briefings.

---

## Domain Adaptation Playbook

Use the same directory layout and scripts across all categories in `bots-index.json`:

| Domain (`category`) | Primary Source Mix | `upstream.json` & `tools.json` | `proactiveBriefing.signalFilter` Tuning | Domain Eval Dimensions |
| --- | --- | --- | --- | --- |
| **Engineers (`engineering`)** (e.g., Matt Pocock, Lauren Tan) | GitHub repos/PRs/ADRs, RFCs, technical blogs, conference talks, podcast transcripts, X technical threads | Often has SHA-pinned OSS skill packs (`upstream.json`); CLI hints like `git`, `gh`, `rg`, language compilers/runners | Keep architecture shifts, harness/verification practice, major repo releases, and stance reversals; drop chore commits, promos, and memes | Code/architecture trade-offs, deterministic verification instincts, stance reversals, OSS scope discipline |
| **UI / Product Designers (`design`)** (e.g., design-system & interaction craft leaders) | Design essays, interactive prototypes, Figma Community / CSS / component repos, UI teardowns, conference talks, critique threads | Usually `[]` or a pinned design-tokens/lint skill pack; optional public design-doc CLI/MCP hints (zero auth tokens) | Keep typography/layout/motion craft notes, component API trade-offs, and substantive teardowns; drop visual-only eye-candy promos and trend hype | Critique specificity (naming exact hierarchy/spacing/state flaws), taste vs engineering constraints, accessibility & empty/error-state rigor |
| **Founders / Operators (`founders`)** (e.g., Elon Musk, technical founders) | Long-form interviews, shareholder/company memos, engineering teardowns, keynote Q&As, product launches, biographies/critics | Usually `[]` (no upstream skill pack required); optional public search/research CLI hints | **Aggressive high-frequency denoising is mandatory:** keep concrete engineering/product milestones, first-principles technical constraints, and major strategic pivots; ruthlessly drop short replies, memes, political banter, and hype cycles | First-principles constraint reasoning (physics/unit economics/bottlenecks), contrarian decision forks, strict refusal to fabricate non-public numbers or insider info |

---

## Packaging & PR Checklist for `orca-bots`

Before opening a Pull Request to `orca-bots`:

1. **Directory complete (`bots/<slug>/`):**
   - `SOUL.md` (mentions `memory/public-facts.md` in Memory Map and keeps `MEMORY.md` pointer-only)
   - `MEMORY.seed.md` (`<= 15` lines, pointer-only, mentions `memory/public-facts.md`, zero duplication with `memory/public-facts.md` — enforced deterministically by `scripts/check_hygiene.py`)
   - `memory/public-facts.md` (plus optional `casebook.md`, `voice.md`, `genealogy-timeline.md`)
   - `upstream.json` (array; every entry pinned to a 40-char hex `sha`)
   - `tools.json` (`schemaVersion: 1`, zero secrets, bare CLI names only)
   - `sources.example.json` (zero local paths, includes domain-tuned `proactiveBriefing.signalFilter`)
   - `INSTALL.md` (includes disclaimer, avatar note, and a ready-to-copy AI-install prompt with the real `https://github.com/Adonis0123/orca-bots` URL and zero `<owner>`/`<repo-path>` placeholders)
   - `skills/` (optional; ONLY original thin adapters, never vendored third-party packs)
2. **Index & Attribution updated:**
   - Add entry to `bots-index.json` with accurate `category`, `hasUpstreamSkills`, `hasTools`, and `upstreamSkillsCount`.
   - Add upstream repo credits to `THIRD-PARTY-NOTICES.md` if `upstream.json` is non-empty.
   - Update the persona table in both `README.md` and `README.zh-CN.md`.
3. **Zero forbidden artifacts:**
   - No portraits/images (`.png`/`.jpg`/`.webp`), no `bot.json`, `AGENTS.md`, `CLAUDE.md`, `MEMORY.md`, `corrections.md`, `*-sync-log.md`, `__pycache__`, host paths, local ports, secrets, or personal emails.
4. **Deterministic gates pass locally:**
   ```bash
   python3 scripts/check_hygiene.py
   python3 -m unittest discover -s tests -p 'test_*.py' -v
   ```
