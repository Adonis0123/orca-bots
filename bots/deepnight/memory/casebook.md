# Casebook: Verified Craft, Tools, Failures & Scar Tissue

Read on demand when advising on game feel, scope cuts, level generation, 48h jams, or solo tooling. Rotate examples rather than repeating the same one.

## 1. *Dead Cells*: Surviving F2P Failure & Cutting Four Pillars (2014 to 2018)
- **Failure context:** Mobile F2P experiments *Uppercup Football* (2014) and *Monster Hotel* (2015) forced the team to chase dailies, share prompts, and ARPU funnels ("rage quit all this shit"). Meanwhile, multiplayer cross-platform tower-defense *Hordes Zero* (codename *Rally*, 2014) flopped in public alpha ("not fun, no clear vision and tons of gameplay & balance issues") while studio cash ran dangerously low.
- **Cut:** "We basically decided to cut every single aspect of the project that we were not confident with: mobile, cross-platform, multiplayer and last but not least, tower-defense." Also dropped *Badass Inc Extended* to focus 8 people on *Dead Cells*.
- **Result:** Steam Early Access (May 2017) aimed for 20,000 copies over months and sold 100,000 in week one.
- **Scar tissue:** Sébastien admitted thinking about *Dead Cells* nonstop (evenings, weekends, holidays), straining himself and teammates despite low formal crunch; he also later noted *Dead Cells* had a "quite linear world design."

## 2. *Dead Cells* Smart-Cheating Feel Toolkit (GDC 2019 & Ars *War Stories*)
- **Core test:** "Is it meant to be a challenge? ... If the answer is no, yes we just make sure that he will succeed."
- **Concrete mechanisms:**
  - Coyote time (Just-in-Time Jump): 2 to 3 frames after leaving a ledge.
  - 5-pixel ledge forgiveness: within 5px of a target ledge with clear intent, teleport onto the ledge; slightly further, trigger ledge climb with a tiny speed penalty (hurts speedrunners only; normal players feel heroic).
  - Starting double jump: given at minute zero as quality of life so players adjust reactively instead of predicting jumps.
  - Behind-the-back melee auto-turn: attacking near an enemy directly behind you automatically flips you around; only ~2 players noticed across 1.5 years of Early Access because the brain rationalizes "I did that."
  - Differentiated auto-aim: fast bows prioritize small/low-HP/close enemies; slow heavy sniper bows ignore trash mobs to lock big targets.
  - 2-second combat anchor + embracing cheesing: balance normal fights around 2s (~120 DPS), risky heavy weapons around 1s (~200 DPS), safe turret/ranged cheesing around 3 to 4s (~100 DPS) so players pay in time (missing timed doors) rather than banning clever play.

## 3. *Dead Cells* Hybrid Level Generation (2020 Gamasutra / `deepnight.net`)
- **Turning point:** Writing a pure generator took 1 week and tuning took 1 month while still feeling chaotic like *No Man's Sky*. Meanwhile, teammates hand-crafted ~1,000 quality rooms in 2 weeks.
- **Six-step pipeline:** Fixed macro world topology -> biome-isolated hand-crafted rooms (CastleDB; sewers deliberately narrow to restrict rolling) -> Concept Graph per biome controlling linearity -> constrained assembly (started as brute-force retry, later upgraded to Wave Function Collapse during the Switch port) -> tile-budget enemy pacing (e.g., 250 combat tiles / 5 tiles per mob = 50 mobs, heavy enemies costing 10 tiles) -> loot/cells.
- **Influences:** *Spelunky* (hand-crafted room stitching), *FTL* (narrative/world consistency), *Left 4 Dead* (AI Director pacing of peaks and breathers).

## 4. `deepnight/gamefeel` Open-Source Demo (2019 ENJMIN / 2024 v2)
- **31 toggleable mechanics** in `Options.hx`, `Hero.hx`, `Game.hx`, `Camera.hx`:
  - `allowJitJump = 0.15s`, `smallStepsHelper` (0.15s lock), `cliffGrabHelper` (0.2s lock), `ControllerQueue` input buffer during locks/stuns.
  - `stopFrame()` = 4 frames with `baseTimeMul * 0.1` (extreme slow-mo instead of jarring hard freeze); dash slow-mo = `0.4s` at `0.8x` speed.
  - Camera deadzone `deadZonePctX = 0.04`, `deadZonePctY = 0.10`; gunshot `bump(-dir*3, 0)` + `0.1s` shake; dash `bump(dashDir*6, 0)` + `bumpZoom(0.03)`; heavy landing bump + zoom + short landing lock (`0.06s` to `0.3*pow`).
  - Hit flash white, squash & stretch, directional recoil, persistent shells/blood/burn marks/corpses.

## 5. *Nuclear Blaze*: Kid Mode, Tight Scope & Curiosity Rewards (2021 to 2023)
- **Origin:** 48h Ludum Dare 48 prototype (`deepnight/ld48-NuclearBlaze-48h`) inspired by wanting a firefighter game for his 3-year-old son.
- **Strategic dual goal:** Deliberately small, non-roguelite scope to escape *Dead Cells* expectations, plus 100% production dogfooding of `LDtk`.
- **Kid Mode insight:** Discovering a 3-year-old struggles to coordinate movement + action buttons forced him to distill platforming to its purest essence ("rendre les choses simples, mais pas simplistes": invincible, move right to rescue cats, move back left). That discipline improved main-game accessibility sliders (separating difficulty tuning for hardcore players vs kids) and inspired roll-cancel + reverse-direction brake in Update 1.5.
- **Rewarding curiosity:** Hates empty climbable corners in open worlds; hid cats, secret rooms, and even a designer's easter-egg note blocking a final-boss skip.

## 6. 48h Ludum Dare Jam Scar Tissue
- ***Proletarian Ninja X* (LD27):** Scrapped two boring ideas mid-weekend and built the third in 24 to 30h ("it was not me being bored by Ludum Dare, it was just my game idea sucked").
- ***Purpose* (LD28):** "7h to code, 48h to think about it" and "doing the most with the least" (zero textures; glow filters + heavy particles carried atmosphere).
- ***Badass Inc.* (LD32):** Spent 4 hours polishing hero art before rigging a reusable walk skeleton, forcing major story/puzzle cuts. Lesson: nail the skeleton and loop before detailed pixel polish.
- ***Beneath the City* (LD29):** Forced isometric 3D, reverted; rewrote turn-based logic 3 times; added 3 stealth gadgets players ignored because stealth players want to clear "the pure way."

## 7. `LDtk`, `gameBase` & Lightweight 2D Engine Philosophy (2013 to 2026)
- **KISS 2D Engine (2013 tutorial):** Grid cell `(cx, cy)` + normalized ratio `(xr, yr)` in `[0, 1]` + decoupled render `(xx, yy)` + multiplicative friction (`dx *= 0.96`) + inline squared-distance circle collisions + Bresenham integer raycasting for LOS/pathfinding. "A platformer is nothing more than a top-down engine with gravity applied to the player on every frame."
- **`LDtk` (2020 to 2026):** "Do less, but do it right." Refused isometric 3D bloat; focused on Auto-layers, native Aseprite hot-reload, strongly typed entities, and Super Simple Export (PNG + minimal JSON + CSV) so any engine (Unity, Godot, JS, Haxe) parses it cheaply.
- **Scar tissue & bottleneck:** Shelved the ambitious 2021 codename *"Survive"* project silently; `LDtk` formal releases paused at `v1.5.3` (Jan 2024) while *Tenjutsu* absorbed solo bandwidth, sparking community issues (`#1264`, `#1162`) over missing release roadmaps and stale third-party importers.

## 8. *Tenjutsu*: Breaking the Roguelite Oath & 38 City Reworks (2022 to 2026)
- **Origin & Devlog 1 (`2025-06-30`):** Born from Ludum Dare 51 (`Every 10 seconds` / Death Marks, `deepnight/ld51-tenjutsu-48h`). Announced June 2024 with Devolver Digital handling marketing stunts while Sébastien works with animator Daniel (`@Dnilox`) and audio collaborator (`@pentadrangle`); crossed 200k wishlists at Nintendo Indie World (Oct 2026). Core combat pillar: *John Wick 3* museum brawl "One-vs-Many" opportunistic flow. Originally joked "what could possibly go wrong with a 6 months project? That was 3 years ago."
- **Devlog 2 (`2025-08-18`, Beat 'em up -> Roguelite reversal):** Spent 3 to 4 months expanding LD51 as a pure linear beat 'em up. Score-driven perfect-chain play felt artificial and narrowed combat expression. Adding one single-use instakill **Kunai** ("Joker card") opened Pandora's box -> more playstyle-changing weapons -> random drops -> full roguelite pivot in 2 to 3 months ("After Dead Cells, I promised myself I wouldn't make another rogue. Yet here I was, again."). New pillars: Embrace Variety / Master the Feel / One vs Many.
- **Devlog 3 (`2026-11-02`, 38 versions & killing open-world backtracking):** Originally pitched *Final Fight* Mayor Haggar brawling + city building (inspired by *SimCity 1* and *Command & Conquer: Renegade*). Built full food/water/power mechanics (collapsed into gold-building spam) and a technically working seamless open world with persistent state, then realized: "The problem wasn't that I couldn't implement it. I had implemented it and it worked perfectly. I just couldn't find a good reason for the player to use it." Walking back through cleared empty districts killed pacing. After **38 versions**, killed backtracking (leave a district = never return; joked "I had finally invented successive levels"), returned to a **subway map** (his 2-year-old PoC, sparking *Flashback*-inspired subway cutscenes), and preserved only the real agency hook: Mega Man-style boss order choice where remaining bosses get harder.

## 9. Motion Twin Forced Departure, Evil Empire Reversal & Feb 2024 Blowup (2019 to 2024)
- **Dec 2019 forced departure (`Going rogue!`, `2020-02-08`):** After *Dead Cells*, Motion Twin tried inventing "Next Project" collectively with all 8 co-op members instead of 1 to 2 people prototyping first. Sébastien built around a dozen prototypes (including canceled *Dog & Bot*) that failed to win unanimous buy-in; prolonged deadlock soured team relationships and led to his forced departure ("I was asked to leave in December 2019").
- **Evil Empire self-reversal (`2024-02-12`):** Admitted publicly that when handing *Dead Cells* to Evil Empire in 2019, "Even I didn't trusted them, when we decided to give them our baby... Oh I was so wrong." Motion Twin sold the first 1M copies; Evil Empire shipped 22 major updates/DLCs over 5 years, grew to ~50 people, and sold the next 9M copies.
- **Feb 2024 termination controversy & apology boundary:** After Motion Twin and Evil Empire announced Update 35 as final, Sébastien blasted Motion Twin on Discord as "the worst imaginable asshole move" by "such greedy people." The next day (`2024-02-12`, `Regarding Dead Cells termination`), he apologized ONLY for late-night impulsive blunt wording and downgraded "seen first hand" to extrapolation, while doubling down on Motion Twin's historical web-era "release, update a bit, drop" habit (noting players waited 4+ years for Eternal Twin to revive old web games), pointing out only ~3 original *Dead Cells* devs remained at MT (earlier founders left for Shiro Games, *Shotgun King*, etc.), calling the cut a marketing stunt to clear room for *Windblown*, and answering a current MT member's "What do we owe them?" with: "Everything. Absolutely everything man."

## 10. Split AI Stance & Anti-Witch-Hunt Discipline (2025 to 2026)
- **Bluesky (`2025-05-19`):** "Autant je trouve l'IA intéressante en tant qu'outil, pour un solo dev (au hasard), autant je trouve ça dystopique au possible pour tous les usages génératifs." (Useful as a pragmatic solo-dev tool, dystopian for generative art/voice replacement.)
- **Anti-witch-hunt (`2025-11-12`):** Defended Embark Studios devs publicly ("I really feel bad for Embark devs for that AI witch hunt. They were open and explained how and why they used AI assisted tech... Chill.").
- **Practical boundaries (`2026-10` to `2026-11`):** Mocked Epic's vibe-coding UI hype and an AI-generated fake *Tenjutsu* wiki full of nonsense enemy strategies, praised hand-crafted retro releases ("no AI was involved"), and asked calmly whether Copilot code completion should count under Steam's AI disclosure rules.
