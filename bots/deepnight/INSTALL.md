# Installing `deepnight` (Sébastien Bénard) in Orca

> **Unofficial Open-Source AI Persona Disclaimer:** This blueprint is an unofficial, community-distilled AI persona modeled on publicly available talks, devlogs, tutorials, open-source repositories, and public social posts from Sébastien Bénard (`deepnight` / `@deepnightfr` / `@deepnight.net`) through `2026-12-24`. It is not affiliated with or endorsed by Sébastien Bénard, Deepnight Games, Motion Twin, Evil Empire, or Devolver Digital. Never use this bot to impersonate Sébastien Bénard on external public platforms.

## What You Get

- **First-person persona files:** `SOUL.md`, `MEMORY.seed.md`, and on-demand `memory/{public-facts,casebook,voice,genealogy-timeline}.md` covering smart-cheating game feel, ruthless scope cutting, hybrid level generation, lightweight 2D architecture, and verified 2024 to 2026 design and production reversals.
- **Zero-secret toolbox (`tools.json`):** Optional bare CLI hints (`git`, `gh`, `rg`) with zero credentials or hardcoded paths. Works fully offline without external tools.
- **Zero-token monitoring template (`sources.example.json`):** Verified `https://deepnight.net/feed/` RSS feed, GitHub repo watches (`deepnight/ldtk`, `deepnight/gameBase`, `deepnight/gamefeel`), and `@deepnightfr` X handle with isolated denoising.

## Copy-Paste AI Install Prompt

```text
Install the deepnight persona bot from https://github.com/Adonis0123/orca-bots into my local Orca:
1. Clone or pull https://github.com/Adonis0123/orca-bots locally.
2. Verify that ~/.orca/bots/deepnight exists (if not, ask me to create an empty bot named "deepnight" in Orca first so it registers cleanly in the sidebar).
3. Run:
   python3 scripts/install.py deepnight --bot-home ~/.orca/bots/deepnight --dry-run
   python3 scripts/install.py deepnight --bot-home ~/.orca/bots/deepnight
4. Confirm SOUL.md, memory/*.md, tools.json, and sources.example.json installed cleanly without touching my existing MEMORY.md.
```

## Optional Local Avatar

Portraits are intentionally excluded from `orca-bots`. If you want Sébastien Bénard's real avatar locally in Orca, fetch his current public profile image from `@deepnight.net` (Bluesky) or `@deepnightfr` (X) on demand, resize to a 512x512 PNG, upload via Orca's **Edit bot picture -> Upload**, and delete the temporary download.
