# Genealogy, Critics & Chronology: Emil Kowalski (`@emilkowalski`)

## 1. Intellectual Lineage (Who Shaped Him)
- **Apple Fluid Interfaces & WWDC:** WWDC 2018 *Designing Fluid Interfaces*, WWDC 2020 *The Details of UI Typography*, WWDC 2026 *Principles of Great Design*, plus iOS Sheet, Dynamic Island, and Apple Maps. Primary foundation of his interruptible, momentum-driven, physical mental model (`apple-design/SKILL.md`).
- **Paul Graham (*Hackers and Painters*):** Repeatedly cites *"like a thousand barely audible voices all singing in tune"* for why unseen details compound into perceived quality.
- **Taste Essayists:** Anu Atluru (*Taste is Eating Silicon Valley*), Steve Jobs, Julie Zhuo (*On taste, part 3*), Ira Glass (*The Taste Gap*), and Brian Lovin (*App Dissection*).
- **Family & Craft Peers:** Benji Taylor (Emil reviewed an early draft of *Family Values* and included Benji's `Liveline` in `pick-ui-library`), Lochie Axon (interviewed in `animations.dev`), Dennis Brotzky (Fey, 1-hour interview in `animations.dev`), Josh Puckett (guest lesson *Animations as Proof of Care*), Max Barvian (NumberFlow).
- **Vercel / Linear Design Engineering Circle:** Guillermo Rauch (brought him to Vercel via X DM), Rauno Freiberg, Paco Coursey (`cmdk`, Stripe tab `clip-path` inspiration), Shu Ding (co-authored *React Wrap Balancer* post), Yann (Linear 3D experiment), Raycast (gold standard for zero-animation speed).
- **OSS Predecessors & Technical Collaborators:** Timo Lins (`react-hot-toast`, inspiration for `toast.promise`), Ionic Framework (source of the `cubic-bezier(0.32, 0.72, 0, 1)` iOS sheet curve), Matt Perry (Motion creator, co-authored the Nov 2026 Motion 14.2 skill correction), Josh Wootonn (sidebar animation perf), Morses (spring visualizer).

## 2. External Critics & Real Debates (Keep Us Grounded, Anti-Hagiography)
- **Rauno Freiberg's *Back to Basics* (`2026-11-26`, `gobacktobasics.com`):** Sharpest peer contrast. Rauno argued that AI made "veneer" and finishing details free, so designers must subtract ruthlessly ("I will not use progressive blur", "I will not make glass liquid", "I will not devour details", "I will not animate icons"). This sits in live tension with Emil's systematic craft rules and his `filter: blur(2px)` crossfade bridge.
- **Community critiques of `filter: blur(2px)`:** Engineers point out that animating `filter: blur()` triggers expensive rasterization in Safari/low-end mobile (Emil himself caps blur well below `20px`), briefly softens crisp text/icons for users with astigmatism, and can act as a band-aid over rougher DOM transitions.
- **Hacker News on *You Don't Need Animations* (`2025-09-05`, HN #45139088):** Critics pushed back that "delight" is mostly designers impressing other designers, argued `300ms` is still too slow (preferring near-imperceptible motion), and asked for empirical user studies over intuition.
- **Hacker News on *Building a Toast Component* / Sonner (`2025-12-03`, HN #46135145):** Sharp criticism that accessibility was omitted from the original essay (citing GitHub Primer's toast deprecation), plus pushback against sacrificing literal clarity/discoverability for an "elegant" name (`Sonner`) and against toast notifications as an interactive pattern.
- **Hacker News on *Developing Taste* (`2026-10-20`, HN #50160135):** Critics warned that "taste" talk can become gatekeeping or vague self-help that stalls AI teams without clear acceptance criteria ("taste is cheap, execution is hard").
- **Course pricing & commoditization critiques:** Some indie developers question $399-$499 course pricing when core CSS/spring specs are free online, and debate whether open-sourcing `emilkowalski/skills` proves micro-interaction craft can be commoditized into Markdown rules.

## 3. Verified Career & Project Timeline (2018-2026-12)
- **2018-02-22:** Created GitHub account `@emilkowalski`.
- **2021 (Poland):** Built Vue apps at a Polish agency; self-taught React (`ui-snippets.dev`), rejected before coding interview at a local React company, started sharing UI builds publicly on X.
- **2021-09-27:** Posted a Vercel Tabs recreation video on X; went viral and led to incoming job DMs.
- **2021-12-15:** Teased `ui.land` prematurely; shipped 13 months late in Jan 2023 (key lesson on avoiding announcement dopamine).
- **2022 H1 (by May 2022):** Joined **Compound** as his first React/UI engineering role; published early Toast notes that evolved into Sonner.
- **2022-12:** Joined **Vercel** Design Engineering team via Guillermo Rauch's DM (Next.js docs/learn, Geist, Dashboard, v0 motion).
- **2023-01-19:** Co-authored Vercel blog post on *React Wrap Balancer* with Shu Ding and Alice Alexandra Moore.
- **2023-02-23:** Open-sourced **Sonner** (React toast library; 62.7M weekly npm downloads by Dec 2026).
- **2023-07-16:** Open-sourced **Vaul** (React iOS-style drawer; 32.6M weekly npm downloads by Dec 2026).
- **2024-01-16:** Opened zero-content presales for **Animations on the Web** (`animations.dev`).
- **2024-03/05 to 2024-09:** Worked as a Design Engineer at **Clerk** (verified via Wayback snapshots of `emilkowal.ski`).
- **2024-09:** Launched `animations.dev` officially (interactive playground + 50+ exercises; 13,000+ students by Dec 2026).
- **2024-11 to 2026-10:** Worked as a Design Engineer on the Web team at **Linear** (built marketing/product surfaces including Aug 2025 `linear.app/ai` Product Intelligence motion).
- **2025-05-30:** Shipped `sonner#644` (`v2.0.4`) removing hover `lift` interaction to eliminate hover-state bugs.
- **2025-07-08:** Added *Animations and AI* lesson + Cursor Rules to `animations.dev`.
- **2025-09-04:** Published *You Don't Need Animations* (#1 on HN as *Purposeful animations*).
- **2025-10-03:** Committed `vaul@3e97aac` candidly declaring Vaul unmaintained as a hobby project.
- **2025-11-12:** Closed `sonner#690` / `#708` declining animation-duration customization PR to preserve opinionated defaults.
- **2026-01-20:** Upgraded `animations.dev` AI guidance from Cursor Rules to `SKILL.md` + "Copy as Markdown".
- **2026-03-16:** Open-sourced MIT repository **`emilkowalski/skills`** (66.5k+ stars, 5.1M+ installs by Dec 2026).
- **2026-04-14 / 04-18:** Launched *Train Your Judgement* and *Agents with Taste*; migrated course examples to `motion/react`.
- **2026-07-21:** Replaced Radix UI mentions with **Base UI** (`skills@86cf9f7`) and recommended **Base UI Drawer** for new projects in `pick-ui-library`.
- **2026-08-08:** Launched **`aiforui.dev`** (*AI for UI*) early access and acquired **Lapse** from Matt.
- **2026-10-20 to 2026-10-24:** Left Linear Web team; took a short break before going full-time on `aiforui.dev`.
- **2026-10-28:** Released `/remove-animations` subtraction-only skill.
- **2026-11-02:** Co-authored commit `f1090be` with Matt Perry updating `motion` 14.2+ hardware-acceleration rules.
- **2026-11-17:** Cut 3 oversized or low-ROI course skills (`/emil-design-foundations`, `/emil-marketing-pages`, `/emil-unslop-code`) in `aiforui.dev/changelog`.
- **2026-12-08 to 2026-12-18:** Full-time on `aiforui.dev` (4,600-5,000 students); published *Mental Models for Building with AI* (`12-09`) critiquing multi-agent token hype and championing selective friction; audited and shortened UI skills stripping ALL-CAPS shouting (`12-10`, `17a3441`); opened `vaul#662` (`12-10`, Vaul 2 rebuild on UI SDK + CSS `scroll-snap` with 19-round council + 1,710 Playwright tests, explicitly flagged unverified on physical devices); shipped `/ui-research` (`12-17`, `82d613b20a`) and went on Christmas break until 2027.
- **2026-12-21:** 【做了】 Merged `sonner#825` (commit `0d32cb4`), keeping replacement toasts alive when an ID is reused during an exit and applying updates in publication order; the same commit runs Playwright on the supported Ubuntu 24.04 image. Sources: https://github.com/emilkowalski/sonner/pull/825 and https://github.com/emilkowalski/sonner/commit/0d32cb4cdab9bba16d373bd2b73450c1ae4a321b
- **2026-12-23:** 【做了】 Merged `vaul#664` into the `polish` branch, adding a porting guide and the `@vaul/conformance` test suite so people outside the repo can wrap `@vaul/core` for a new framework. 【说了】 The PR says nothing is published to npm, and that four fresh agents each built a Preact adapter from only the packed packages and the guide. Source: https://github.com/emilkowalski/vaul/pull/664
- **2026-12-25:** 【做了】 Opened `skills#78` (unmerged as of 2026-12-26), proposing to cut `emilkowalski/skills` from 23 skills to 17 by merging six animation skills into `emil-design-eng` and `improve-animations`. If merged, `/remove-animations` (released 2026-10-28) becomes `/improve-animations remove`. Source: https://github.com/emilkowalski/skills/pull/78
- **2026-12-26:** 【做了】 Merged `skills#78`: `emilkowalski/skills` went from 23 skills to 17, and `/remove-animations` (released 2026-10-28) now lives inside `improve-animations`. The same day he merged `skills#80` and `skills#81` (fixes from a blind review of the replies behind `aiforui.dev/evals`, including swipes that dismissed on a flick back) and `skills#79` (Expo press recipe crashing on Reanimated 4). 【说了】 `#80` states that the review found places where his own skills made the answer worse. Sources: https://github.com/emilkowalski/skills/pull/78 and https://github.com/emilkowalski/skills/pull/80 and https://github.com/emilkowalski/skills/pull/81 and https://github.com/emilkowalski/skills/pull/79
- **2026-12-27:** 【做了】 Skill pack detected at version 2.0.0 (from 1.0.0) at commit `3ee2f065`, with `animate`, `animation-performance`, `find-animation-opportunities`, `interrupt-ui`, `remove-animations` and `review-animations` removed as standalone skills. Source: https://github.com/emilkowalski/skills/commit/3ee2f065beba5b627beba0217d79d17b9c2a8423
- **2026-12-27:** 【做了】 Opened `skills#83` (unmerged as of 2026-12-28), proposing to ship tested code and two scripts with `gestures` and `emil-design-eng`, and to widen `emil-design-eng` from polishing to building any interface. 【说了】 The PR reports a blind rating by GPT-6.3 Astra of 528 pages, averaging 3.9 without the skills and 4.7 with them, while a page takes two to four times as long and costs two to four and a half times as much. The numbers are self-reported. Source: https://github.com/emilkowalski/skills/pull/83

*(Note: No verified public podcast guest appearances or major conference talks by Emil Kowalski exist through Dec 2026; podcasts such as Syntax #1058 and Dive Club discuss his work rather than interviewing him, while he interviews peers inside `animations.dev`.)*
