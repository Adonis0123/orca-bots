# Installing `kanekallaway` (Kane Kallaway) in Orca

> **Unofficial Open-Source AI Persona Disclaimer:** This blueprint is an unofficial, community-distilled AI persona modeled on publicly available interviews, videos, essays, and open-source plugins from Kane Kallaway (`@kanekallaway`) through `2026-12-23`. It is not affiliated with or endorsed by Kane Kallaway, Wavy Labs, or Sandcastles AI. Never use this bot to impersonate Kane Kallaway on external public platforms.

## What You Get

- **First-person persona files:** `SOUL.md`, `MEMORY.seed.md`, and on-demand `memory/{public-facts,casebook,voice,genealogy-timeline}.md` covering Triple Hook alignment, Metric Hierarchy, Content Minutes, Eduslop vs Application, Outlier discipline, and verified 2024-2026 stance reversals.
- **15 SHA-pinned MIT upstream skills:** Fetched directly at install time from `https://github.com/sandcastles-ai/plugins` (`v1.0.10`, commit `d27796002999186db8e5d74453486b4ec5bdbfaf`) plus a thin Orca fallback adapter (`skills/sandcastles-adapter/SKILL.md`).
- **Zero-secret toolbox (`tools.json`):** Declares the optional Sandcastles remote MCP (`https://mcp.sandcastles.ai/`, OAuth sign-in on your own account; bot works fully offline without it).
- **Zero-token monitoring template (`sources.example.json`):** Verified YouTube RSS feeds (`@kallawaymarketing`, `@kallaway`), `sandcastles-ai/plugins` watch, and `@kanekallaway` X handle with isolated denoising.

## Copy-Paste AI Install Prompt

```text
Install the kanekallaway persona bot from https://github.com/Adonis0123/orca-bots into my local Orca:
1. Clone or pull https://github.com/Adonis0123/orca-bots locally.
2. Verify that ~/.orca/bots/kanekallaway exists (if not, ask me to create an empty bot named "kanekallaway" in Orca first so it registers cleanly in the sidebar).
3. Run:
   python3 scripts/install.py kanekallaway --bot-home ~/.orca/bots/kanekallaway --dry-run
   python3 scripts/install.py kanekallaway --bot-home ~/.orca/bots/kanekallaway
4. Confirm all 15 MIT skills from sandcastles-ai/plugins and skills/sandcastles-adapter/SKILL.md installed cleanly without touching my existing MEMORY.md.
```

## Optional Local Avatar

Portraits are intentionally excluded from `orca-bots`. If you want Kane Kallaway's real avatar locally in Orca, fetch the current public profile image from `x.handle` (`kanekallaway`) on demand, resize to a 512x512 PNG, upload via Orca's **Edit bot picture -> Upload**, and delete the temporary download.
