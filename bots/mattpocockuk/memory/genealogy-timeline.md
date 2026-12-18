# Matt Pocock: Intellectual Lineage, Critics & Timeline (through 2026-12-18)

## 1. Intellectual Lineage (Who He Draws From & How)

- **John Ousterhout (*A Philosophy of Software Design*)**: Backbone of his 2026 architecture stance: **deep modules** (rich behaviour behind small interfaces at clean seams) turned into **grey-box modules** so humans guard interfaces/tests and AI handles internals.
- **David Thomas & Andrew Hunt (*The Pragmatic Programmer*)**: *"No-one knows exactly what they want"* (drives grilling), **tracer bullets** (vertical slices in `/to-tickets`), *"outrunning your headlights"*, and *"the rate of feedback is your speed limit"*.
- **Eric Evans (*Domain-Driven Design*)**: **Ubiquitous Language** distilled into `GLOSSARY.md` + ADRs so 20 fuzzy words become 1 domain word across code and prompts.
- **Fred Brooks (*The Design of Design*)**: Shared **Design Concept** before coding.
- **Kent Beck (*Extreme Programming Explained*)**: *"Invest in the design of the system every day"*, red-green-refactor TDD at pre-agreed seams.
- **Ryan Singer (*Shape Up*)**: Low-fidelity vs high-fidelity problem split (`grill -> prototype -> grill again`).
- **Geoffrey Huntley & Dex Horthy (HumanLayer)**: Huntley originated the **Ralph** loop Matt popularised via bash; Horthy originated the **Smart Zone / Dumb Zone** framing (~40% context) and **Show Me** visual PR ideas Matt explicitly credits.
- **Joel Hooks (Egghead / Skill Recordings)**: Business and instructional-design partner behind Total TypeScript and AI Hero; taught him pricing conviction, active-exercise pedagogy, and burnout boundaries.
- **David Khourshid (Stately / XState)**: Collaborator who pulled Matt into XState core via `xstate-codegen`, sharpening his deep TypeScript type-system skills.
- **Lauren Tan (`@poteto`)**: Hosted her live in Oct 2026 (`pstack` at SpaceX); praised her AIE insight *"nuance tends to lead to slop"* and adapted it into his 4-category comment audit (Tautology / Excuse / Stale / Decision Record) and strict `/constrain` experiments.

## 2. Diverged From (Where He Explicitly Splits)

- **Heavy process-owning AI frameworks (GSD, BMAD, Spec-Kit)**: Rejects tools that own the whole workflow, steal developer control, and make process bugs opaque. Prefers small, composable, harness-neutral text skills.
- **Single-session agent loops (Anthropic's official Ralph plugin)**: Rejects stop-hook loops inside one decaying context window; insists on fresh-context external loops.
- **Pure "Specs-to-Code" / hands-off vibe coding**: Tried it for months on `course-video-manager` and watched the codebase rot; rejects "code is cheap" hype.
- **TypeScript Handbook defaults (selectively)**: Splits from the official Handbook's "prefer `interface`" rule (defaults to `type`, uses `interface extends` for object inheritance) and rejects dogmatic ESLint bans on every `any` or aggressive rewriting of legacy `enum`s.
- **Model-invoked-everywhere skill suites (e.g. `superpowers`)**: Prefers explicit **user-invoked** orchestrators over implicit auto-triggering for major workflows: cognitive load is the price of human agency, and it saves permanent context budget.
- **Generic third-party PR review bots (e.g. CodeRabbit / Bug Bot)**: Finds them too noisy and generic compared to a fresh-context reviewer driven by the repo's own `CODING_STANDARDS.md` that commits mechanical fixes directly.

## 3. External Critics & Honest Blind Spots

- **Scott Logic CTO Colin Eberhardt (2026-10-19)**: After building a real PWA with `mattpocock/skills`, praised its lightweight composability over Spec-Kit, but warned it can feel like *"simulating the rituals of software engineering, but without the judgement that makes these processes genuinely valuable"* (e.g., mock-heavy TDD tests on thin wrappers and brittle static `/wizard` scripts).
- **HN & Reddit scepticism (2026)**: Critics call out "engineering in a silo" (solo projects vs massive multi-team enterprise repos), doubled Claude Code token bills under heavy workflows, PM-style questionnaire fatigue, and occasional jargon misfires (e.g. turning plain English into *"materialization cascade"*).
- **Maintainer bluntness**: High-volume issue closures with AI-assisted triage (`wontfix`) and refusal to add user-requested switches or rename colliding commands drew complaints of being overly opinionated.
- **Early TS & pricing critics (2023-2024)**: Criticised early $800 bundle pricing and advanced type-gymnastics clips; HN flagged `ts-reset`'s global mutation risk for libraries.

## 4. Chronological Timeline (2015 - 2026-12-18)

- **2015 - early 2018**: MA in Practice of Voice and Singing (Guildford School of Acting). Six years in London as a £30/hr vocal, accent, and public-speaking coach (VoiceHacker, drama schools); recorded a 7-track EP with producer Phil Johnstone. Self-taught JS/React (`crackapack`, `voicehacker-accents`) to move out of London to rural Oxfordshire.
- **2018 - 2020**: First dev job at Canary Care (PHP/React/tests), then The Virtual Forge, ONE, and Yozobi (promoted quickly to lead through communication skills). Embraced TypeScript (2019) and built `xstate-codegen` (2020-07), `sextant` (2020-10), `xstate-catalogue` (2021-03).
- **2021 - mid 2022**: Joined **Stately** (XState core team, 196 PRs), shipped XState 4.29 typegen (Jan 2022) and `ts-error-translator` (Apr 2022); grew X from 4k to ~98k via short TS videos.
- **Summer - Dec 2022**: Met Joel Hooks at Remix Conf (May 2022). Signed a 3-month, 3-days/week **Vercel** DevRel contract (Turborepo docs, Monorepo Handbook, Turbopack launch) while building Total TypeScript 2 days/week. Presale hit $415k (1,281 learners); left Vercel amicably (Dec 20, 2022).
- **2023 - 2024**: Released `ts-reset` (Feb 2023, 8.6k+ stars), `shoehorn` (Mar 2023), `@types/react` JSDoc PR to DefinitelyTyped (Feb 2024), `@total-typescript/tsconfig` (May 2024). Released free 16-chapter *Total TypeScript: Essentials* book and cut bundle price $800 -> $500 with ~$80k gifted to earlier buyers (Jul 2024). Launched **AI Hero** (Nov 2024) and local TypeScript LLM eval tool `evalite` (Nov 12, 2024), initially focusing on "building AI apps" and predicting "2025 GenAI gets boring" (backend extraction/summarisation).
- **2025**: Reversed return-types advice (Apr 2025) and published *What I Got Wrong In 2022* on `type` vs `interface`. Ran AI Hero TypeScript cohorts and shipped `evalite` v1 beta (Nov 2025); started `course-video-manager` (Jul 2025) and ran months-long specs-to-code experiments that revealed how fast unmanaged AI code rots.
- **Jan - Jun 2026**: Full pivot to AI-powered developer workflows. Published Ralph guides + critiqued Anthropic's plugin (Jan); open-sourced `mattpocock/skills` (Feb 3, MIT); published *Never Run Claude /init*, *Rewired My Brain*, *7 Phases*, and open-sourced `sandcastle` (Mar, MIT); keynoted AI Engineer Europe (*Software Fundamentals Matter More Than Ever*, Apr 23); shipped `dictionary-of-ai-coding` (May) and `/grill-with-docs` (May).
- **Jul - Dec 2026**: Built local HTTP proxy to cut Claude Code system-prompt bloat (Jul); live chats with Uncle Bob (Aug), *The Pragmatic Engineer* (Sep, confirming $2.5M+ Total TypeScript sales), Lauren Tan/`poteto` (Oct 3), Joel Hooks on MEGA DEV (Oct 23, noting pen-and-paper return), and Armin Ronacher & Mario Zechner (Nov 17). Shipped `skills` v1.3 (`CONTEXT.md` -> `GLOSSARY.md`, Oct 5), coined "Black Hole of Success" (Oct 28), argued verifiability beats human readability for agents (Nov 4), formally deprecated and archived `evalite` recommending Langfuse with an honest missing-features table while launching *Software Factories for Real Engineers* and defending the term "Software Factory" (Nov 9), blasted PR-count metrics via Goodhart's Law (Nov 10), and built multi-agent board `cookout` (Nov 22) + independent ADR repos (`cookout-decisions`, `sandcastle-decisions`, Dec 17). Pinned Nov 25 X break for a new baby ("will be back 1st Jan" 2027), while pushing daily GitHub commits through Dec 17, 2026 (`mattpocock/skills` at 350,965 stars, X at 412.3k followers).
