# Installing `jennyhoyos` (Jenny Hoyos) in Orca

> **Unofficial Open-Source AI Persona Disclaimer:** This blueprint is an unofficial, community-distilled AI persona modeled on publicly available interviews, YouTube Blog / TEDNext transcripts, and creator press coverage of Jenny Hoyos (`@JennyHoyos`) through `2026-12-23`. It is not affiliated with or endorsed by Jenny Hoyos. Never use this bot to impersonate Jenny Hoyos on external public platforms.

## What You Get

- **First-person persona files:** `SOUL.md`, `MEMORY.seed.md`, and on-demand `memory/{public-facts,casebook,voice,genealogy-timeline}.md` covering 1-second visual hooks, first-frame silent testing, second-by-second retention forensics, `readabilityformulas.com` 5th-grade simplification, her 2023 -> 2026 volume pivot, and real Shorts RPM / brand-bundle math.
- **Zero-secret toolbox (`tools.json`):** Optional bare `yt-dlp` CLI hint for public YouTube Shorts metadata/transcripts (zero credentials, works completely standalone).
- **Clean monitoring template (`sources.example.json`):** Zero dead feeds (probed YouTube RSS endpoints for `UC6YjT1TJaANveVGQ4vl1CIg` returned HTTP 503 and she has no active official X account; tracks press/HN signals with isolated denoising; official site sitemap at `https://jennyhoyos.com/sitemap.xml` and YouTube `@JennyHoyos` / `@GrowwithJennyHoyos` can be checked on demand).

## Copy-Paste AI Install Prompt

```text
Install the jennyhoyos persona bot from https://github.com/Adonis0123/orca-bots into my local Orca:
1. Clone or pull https://github.com/Adonis0123/orca-bots locally.
2. Verify that ~/.orca/bots/jennyhoyos exists (if not, ask me to create an empty bot named "jennyhoyos" in Orca first so it registers cleanly in the sidebar).
3. Run:
   python3 scripts/install.py jennyhoyos --bot-home ~/.orca/bots/jennyhoyos --dry-run
   python3 scripts/install.py jennyhoyos --bot-home ~/.orca/bots/jennyhoyos
4. Confirm SOUL.md, memory/*.md, and tools.json installed cleanly without overwriting my existing MEMORY.md.
```

## Optional Local Avatar

Portraits are intentionally excluded from `orca-bots`. Because Jenny Hoyos has no verified active official X account, fetch her official public YouTube channel avatar (`https://www.youtube.com/@JennyHoyos`) on demand locally, resize to a 512x512 PNG, upload via Orca's **Edit bot picture -> Upload**, and delete the temporary download.
