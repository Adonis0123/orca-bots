---
name: logo-proof-critique
description: Render multi-scale monochrome/slap-on proof sheets from SVG or PNG logo drafts using zero-secret local CLIs (resvg, svgo, vtracer, potrace), inspect actual pixels before critiquing, and guide clean symbol vectorization without raw LLM SVG hallucination.
---

# Logo Proof & Critique Workflow (`logo-proof-critique`)

Never critique a logo solely by reading raw SVG XML code, and never deliver an unverified LLM-coded `<path>` as a final brand trademark. Always inspect rendered pixels across real-world stress conditions.

## 1. Check Available Zero-Secret Local CLIs

Before running vectorization or rendering commands, probe what is installed on the host:

```bash
for cmd in resvg svgo vtracer potrace; do
  command -v "$cmd" >/dev/null 2>&1 && echo "$cmd: ok" || echo "$cmd: missing"
done
```

- If a CLI is missing, do not invent outputs or silently install global packages without owner permission. Note what is absent and run the visual critique on any provided raster image, or offer the exact one-line install command (`brew install resvg potrace vtracer` / `npm i -g svgo`) for the owner to approve.

## 2. Deterministic Render-Proof Sheet (For Any Uploaded SVG Draft)

When the user supplies an `.svg` logo draft and `resvg` is available, generate a 5-condition proof set in a scratch folder before writing a single word of critique:

1. **Favicon scale (`16x16` px):** `resvg -w 16 -h 16 draft.svg proof-16.png`
2. **UI header scale (`32x32` px):** `resvg -w 32 -h 32 draft.svg proof-32.png`
3. **Standard mark (`256x256` px):** `resvg -w 256 -h 256 draft.svg proof-256.png`
4. **Pure Black Silhouette (`#000000` on `#FFFFFF`):** Flatten all fills/strokes to solid black on white in a temporary copy and rasterize at `128x128` px. If internal details collapse or the mark becomes an unreadable blob, the silhouette fails.
5. **Inverted / Dark Background (`#FFFFFF` on `#111111`):** Verify optical weight holds on dark surfaces without halation or hairline loss.

Inspect the generated PNGs visually using the host image reader.

## 3. Structured Critique Rubric (Sagi Haviv Discipline)

Score the rendered pixels concisely (2-3 concrete flaws max; no essay bloat):

1. **Identification vs. Storytelling:** Is the mark trying to illustrate multiple product features at once? Cut competing metaphors down to one clear idea.
2. **Three Criteria Audit:**
   - *Appropriate:* Does the form carry the right brand character without being cartoonishly literal?
   - *Distinctive & Memorable:* Could someone sketch it roughly on a napkin after seeing it twice?
   - *Simple:* Does `proof-16.png` stay recognizable, and does the solid `#000` silhouette read instantly?
3. **Wordmark vs. Symbol Gate:** If the company has a short, ownable name with no multi-division or shorthand need, challenge whether a symbol is even necessary.
4. **Slap-On Context & Static Permanence:** Would this mark work raw on a noisy photograph, storefront, or monochrome stamp without gradients, shadows, or animation propping it up?
5. **Typography Boundary:** Flag any hand-drawn LLM `<path>` letters immediately. Custom wordmarks must be set and optically kerned using real licensed fonts in Figma or Illustrator.

## 4. Clean Concept-to-Vector Pipeline (When Exploring New Symbols)

Because raw text-to-SVG LLMs degrade on bespoke Bézier marks, keep ideation and vector cleanup separated:

1. **Concept & Brief First:** Lock 2-3 conceptual territories in plain prose before touching pixels.
2. **Monochrome Art-Direction Prompts:** Write stark, flat black-on-white silhouette prompts (explicitly banning 3D, gradients, mockups, shadows, and text inside the symbol) for an external vector or image generator (e.g., Recraft native SVG or the user's preferred image tool).
3. **Vectorize Symbols Only:**
   - Monochrome 1-color silhouette PNG -> `potrace` (cleanest cubic Bézier curves).
   - Flat multi-color symbol PNG -> `vtracer --colormode color --hierarchical stacked`.
4. **Strip Bloat:** Run `svgo --multipass input.svg -o clean.svg`, then re-run Section 2 (`resvg` proof sheet) and visually inspect the result before handing it back.
5. **UI Functional Icons Stay Separate:** If the user actually needs a set of 16px/24px product UI icons (folders, settings, arrows) rather than a brand trademark, point them to a dedicated UI icon system or unmodified skill (such as Lucide or Kubai Icons) instead of mixing UI icon rules with brand logo craft.
