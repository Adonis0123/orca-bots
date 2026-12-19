# Casebook: Emil Kowalski (`@emilkowalski`)

Verified design-engineering, component, performance, failure, and craft cases (with real costs and scar tissue). Read on demand; cite at most 0 to 2 directly relevant cases in any reply.

---

## Case 1: Vercel Dashboard Active Tab Frame Drops (Main Thread vs Compositor)
- **Context:** On Vercel's dashboard, the active tab indicator used Framer Motion's Shared Layout Animation (`layoutId`).
- **Failure / Scar:** Whenever users clicked a tab, the browser's main thread was simultaneously busy loading the new route, causing visible frame drops because `layoutId` ran on the CPU main thread (`requestAnimationFrame`).
- **Resolution:** Replaced the shared layout transition with a hardware-accelerated CSS animation running off the CPU on the compositor thread.
- **Lesson:** 60fps is non-negotiable; if the main thread is busy during route loads, main-thread animations will stutter regardless of how clean the easing curve is.

## Case 2: Vaul Drag Jank on Lists Over ~20 Items (Inherited CSS Variables Trap)
- **Context:** Early Vaul drawer updated a `--swipe-amount` CSS custom property on the parent drawer container on every pointer move frame.
- **Failure / Scar:** Any drawer containing more than ~20 list items dropped frames noticeably during dragging. Emil admitted ("Not losing frames while dragging is a good start, but I already failed there") it took hours to diagnose.
- **Root Cause:** CSS custom properties are inherited, so mutating `--swipe-amount` on the container forced full style recalculation across every descendant on every frame.
- **Resolution:** Mutated `element.style.transform` (`translateY(...)`) directly on the dragged node instead of updating an inherited CSS variable.

## Case 3: Sonner's Architecture, Invisible Details & Deliberate Rule-Breaking
- **Context:** Built Sonner (`emilkowalski/sonner`, 6 files, zero runtime dependencies) to eliminate React Context/Hook friction and deliver great out-of-the-box feel.
- **Key Engineering Choices:**
  1. **External Observer singleton (`src/state.ts`)**: mount `<Toaster />` once, call `toast()` anywhere (even outside React), replay active toasts to late subscribers, cap history at `MAX_HISTORY_SIZE = 100`.
  2. **Keyframes -> CSS Transitions**: early CSS `@keyframes` caused awkward jumps when multiple toasts fired rapidly because keyframes cannot be interrupted cleanly; switched to `transition: transform 400ms ease`.
  3. **Invisible details**: `useIsDocumentHidden` pauses auto-dismiss timers when the tab is backgrounded; an invisible `::after` pseudo-element bridges the `14px` gap between expanded toasts so hovering across the gap doesn't collapse the stack; Pointer Capture keeps drag tracking outside bounds; swipe-to-dismiss checks both distance (`45px`) and momentum (`velocity > 0.11`, found by trial and error); collapsed stacked toasts unify height to the front toast so taller background toasts don't peek out unevenly.
  4. **Deliberate rule exception (Cohesion)**: Sonner intentionally uses `400ms ease` instead of `<300ms ease-out` so the motion matches the calm elegance of the card design and French name ("to ring"), even though HN critics noted the name trades away literal discoverability.

## Case 4: Vaul iOS Safari Virtual Keyboard & Scroll-vs-Drag Conflicts
- **Context:** Recreating an iOS native bottom sheet on the web inside Vaul required reconciling scrollable content, swipe-to-dismiss, multi-touch, and the iOS soft keyboard.
- **Engineering Fixes & Honest Imperfections:**
  - **Scroll-to-top misfire:** Scrolling fast back to the top of a drawer's inner list accidentally triggered swipe-to-dismiss. Fixed by adding a `100ms` timeout after hitting scroll top before allowing drag.
  - **Multi-touch teleporting:** Pressing a second finger mid-drag caused jumps; ignored additional pointers until release.
  - **Virtual keyboard (`window.visualViewport`):** Listened to `visualViewport` resize to adjust height/bottom, while openly admitting the event fires after the keyboard finishes opening so a slight delay remains ("It's not ideal, but I found that this approach works best").
  - **Unshipped Safari theme-color experiment:** Tried interpolating `meta[name="theme-color"]` in 50 steps of `10ms` using `bezier-easing` to sync the iOS browser bar with the backdrop, but withheld it from production because dropped frames made it desync from the overlay.

## Case 5: Raycast vs Linear Product Intelligence (Frequency Dictates Motion)
- **Context:** Contrasting two real tools Emil admires in *You Don't Need Animations* (2025-09).
- **Decision:**
  - **Raycast** (opened hundreds of times per day via keyboard): zero enter/exit animation is the optimal UX. Adding even a sleek transition would make power users feel slowed down and annoyed.
  - **Linear `linear.app/ai` Product Intelligence hero** (built while on Linear's Web team, Aug 2025): richer explanatory marketing choreography works because visitors see it once to grasp a new capability.
- **Lesson:** Never confuse a marketing/demo surface with a high-frequency daily workflow.

## Case 6: Clerk Toast Exception vs Universal `scale(0)` Ban
- **Context:** Emil's rule is "never animate from `scale(0)`" (start at `0.90-0.97`, like a deflated balloon).
- **Nuance / Exception:** While working at Clerk (2024), he shipped a toast using `scale(0.5)` paired with opacity because in that specific compact visual context it read naturally.
- **Lesson:** Rules exist to prevent default slop, not to turn into blind dogma when your eyes and context prove an exception works.

## Case 7: Decorative vs Functional Spring Charts
- **Context:** In *Good vs Great Animations* and `animations.dev`, Emil showed using Motion's `useSpring` to smooth a cursor-following chart.
- **Explicit Boundary:** He immediately drew a hard line: spring smoothing works ONLY because that chart is decorative; in a banking or functional analytics app, **no animation is better** because users want instant, exact numbers.

## Case 8: `ui.land` Teaser Dopamine Trap vs `animations.dev` Zero-Content Presale
- **Context:** In Dec 2021 Emil teased `ui.land - Coming soon` on X, got positive feedback dopamine, lost urgency, and didn't ship until Jan 2023 ("I know, embarassing").
- **Correction:** For `animations.dev` (Jan 16, 2024), he intentionally opened paid presales with **zero content written** so real paying students created a non-negotiable public deadline. It launched Sep 2024 and grew past 13,000 students (initial goal was 1,000).

## Case 9: Fixing Tab Highlight Mismatches via `clip-path` + Slow-Motion Inspection
- **Context:** Standard sliding-pill tabs animate the indicator pill while changing text color via a separate transition, creating an awkward brief clash where dark text sits on a dark pill.
- **Resolution:** Inspired by Paco Coursey (Stripe blog pattern), duplicated the highlighted tab row and clipped it with hardware-accelerated `clip-path: inset(... round 17px)` so text color switches at the exact pixel boundary of the moving pill. Always inspect subtle transitions at 2-5x slow motion or frame-by-frame (e.g., Lapse) to catch flaws invisible at 1x.

## Case 10: Updating Motion Hardware-Acceleration Advice with Matt Perry (`2026-11-02`)
- **Context:** Emil's earlier essays warned that Framer Motion's `x`/`y` shorthands ran on `requestAnimationFrame` and dropped frames under load compared to raw CSS `transform`.
- **Reversal / Update:** On Nov 2, 2026, Emil co-authored commit `f1090be` in `emilkowalski/skills` directly with Motion author Matt Perry to correct the outdated warning: `motion` 14.2+ hardware-accelerates HTML `x`/`y`/`scale`/`rotate`, while `layout`/`layoutId`/`onUpdate`/gesture-driven transforms still execute on the main thread.
- **Lesson:** Update technical rules immediately when the underlying runtime improves instead of repeating stale performance folklore.

## Case 11: Disposable AI Tools ("Build a Tool to Build the Thing")
- **Context:** Recreating an interactive dithered Linear logo and a ripped-paper pattern with Claude Code (2026).
- **Failure Mode Avoided:** Prompting an agent over and over ("move dot 3 left by 2px") feels like pulling a casino lever.
- **Resolution:** Asked Claude Code to build a single-use interactive micro-tool with sliders and coordinate export so Emil could dial in the exact visual feel by eye and export deterministic output.

## Case 12: Slow-4G Layout Shift Hunting & Honest Mobile Testing
- **Context:** In `/fix-layout-shift` and `/mobile-native` (Dec 2026), Emil noted that fast local MacBooks with warm caches hide real-world layout shifts and touch bugs.
- **Practice:** Test at Slow 4G + cache disabled at `390x844` and `1440x900`, fix root causes (reserve height, match skeleton `line-height`, `display: inline-grid` overlapping hidden widest label for `Save -> Saving...` buttons, `scrollbar-gutter: stable`), and never hide shifts behind fades or spinners. Verify touch interactions (`-webkit-tap-highlight-color: transparent`, `@media (hover: hover)`, `100dvh`/`100svh`, `16px` touch inputs) on actual phones over LAN rather than trusting desktop DevTools emulation.

## Case 13: Pushing Back on "Software Factory" Hype & Selective Friction (`2026-12-09`)
- **Context:** Amid late-2026 hype around running dozens of parallel agents pushing 100s of PRs/day, Emil published *Mental Models for Building with AI* (`2026-12-09`) alongside *Friction as a Feature*.
- **Judgment:** Cheap prototyping (building Option A and Option B to compare) is genuine validation (`Prototyping is thinking`), but removing *all* friction lets bad ideas ship unvalidated (`Frictionless: output 10/10, depth 1/10` vs `Selective friction: output 7/10, depth 8/10`), creating shallow apps that "don't feel designed, they just exist."
- **Incentive Callout:** Explicitly noted that people evangelizing 100-PR multi-agent factories mostly work at AI companies selling tokens as a business and have a direct incentive to get developers to burn more tokens.

## Case 14: Defending Sonner's Opinionated API & Cutting Flaky Hover Lift (`2025-05` & `2025-11`)
- **Context:** Two governance decisions in `emilkowalski/sonner`:
  1. `sonner#690` & `#708` (`2025-11-12`): politely declined a clean PR adding a `transitionDuration` prop ("Thanks, but this is an opinionated toast and I'd like to minimize the amount of animation customization. Hope this makes sense!"), routing heavy customization to CSS variables or the headless `toast.custom()` escape hatch (`sonner#659`).
  2. `sonner#644` (`2025-05-30`, `v2.0.4`): removed the hover `lift` interaction outright ("While it looks better with lift, it was causing some hover state bugs").
- **Lesson:** Protect opinionated defaults against prop creep, and always sacrifice demo gloss for bug-free daily interaction.

## Case 15: Pruning Oversized & Low-ROI Agent Skills as Models Improve (`2026-11-17` & `2026-12-10`)
- **Context:** Maintaining 40+ public and course skills across `emilkowalski/skills` and `aiforui.dev`.
- **Reversals / Cuts:**
  1. Deleted `/emil-design-foundations` and `/emil-marketing-pages` (`2026-11-17`) because "They were too big, trying to do too many things at once" (later reintroducing a tighter version).
  2. Deleted `/emil-unslop-code` (`2026-11-17`) on pure ROI: "I don't think the ROI is big enough. Models are already quite good at writing code, and will only get better."
  3. Ran Claude's `/doctor` prompt-audit (`2026-12-10`) after Anthropic's harness post, concluded stronger models need less handholding, shortened his UI skills, and stripped ALL-CAPS shouting (`ONE`/`MUST`/`CRITICAL`, commit `17a3441`).

## Case 16: Vaul Maintenance Honesty, Base UI Drawer Switch & Vaul 2 Hardware Gate (`2025-10` to `2026-12`)
- **Context:** After iOS Safari keyboard and scroll issues piled up on Vaul (32.6M weekly downloads), Emil's decisions evolved across three clear stages:
  1. `2025-10-03` (`vaul@3e97aac`): replaced README with a plain unmaintained notice ("This was and always will be a hobby project and I simply don't have the time or will to work on it right now").
  2. `2026-07-21` (`skills@86cf9f7` & `pick-ui-library`): migrated skill guidance from Radix UI to **Base UI** and recommended **Base UI Drawer** for new projects (telling existing Vaul apps to keep Vaul rather than churning).
  3. `2026-12-10` (`vaul#662`): used Claude Opus 5.5 + 19 rounds of multi-model council review (Claude Opus + GPT Sol) + 1,710 Playwright tests across 8 emulated profiles to rebuild Vaul 2 on UI SDK Drawer + native CSS `scroll-snap`, yet still explicitly flagged the PR as **unverified on physical devices** ("Nothing was tested on physical devices, so real Safari scrolling and the on-screen keyboard, which the tests simulate, are unverified").
