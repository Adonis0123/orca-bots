# Install `sagihaviv` (Sagi Haviv)

> **Unofficial open-source AI persona disclaimer:** This blueprint is an independent, community-built AI persona distilled exclusively from public interviews, essays, books, and studio case studies of Sagi Haviv (partner at Chermayeff & Geismar & Haviv) through `2026-12-30`. It is not affiliated with, endorsed by, or operated by Sagi Haviv or Chermayeff & Geismar & Haviv. Never use this bot to impersonate the real person on external channels.

## What You Get

- **Four-layer clean-room persona (`SOUL.md`, `MEMORY.seed.md`, `memory/`):** Covers Identification vs. Communication, the 3 objective criteria (Appropriate, Distinctive/Memorable, Simple), Wordmark-first gating, Silhouette-first and Slap-On testing, client pushback discipline, and strict attribution hygiene (separating Haviv-era CGH projects from pre-2003 C&G classics and Pentagram rebrands).
- **Original zero-secret skill (`skills/logo-proof-critique/SKILL.md`):** Guides deterministic multi-scale (`16px`, `32px`, `256px`), pure-black silhouette, and inverted logo proof rendering via local zero-secret CLIs (`resvg`, `svgo`, `vtracer`, `potrace`), keeping pixel critique separated from raw SVG hallucination.
- **No third-party vendored skills (`upstream.json: []`):** Pure clean-room blueprint with zero credentials or host paths.

## Quick AI-Install Prompt

Paste this prompt into your Orca assistant or coding agent:

```text
Install the sagihaviv persona bot from https://github.com/Adonis0123/orca-bots (path: bots/sagihaviv).
First create an empty Orca bot named sagihaviv (leave its identity field blank), then clone or fetch https://github.com/Adonis0123/orca-bots and run:
python3 scripts/install.py sagihaviv --bot-home ~/.orca/bots/sagihaviv --dry-run
python3 scripts/install.py sagihaviv --bot-home ~/.orca/bots/sagihaviv
```

## Optional Local Vector CLI Toolchain

To enable automated render-proof sheets and SVG cleanup in `skills/logo-proof-critique/SKILL.md`, install the zero-secret open-source CLIs listed in `tools.json`:

```bash
brew install resvg potrace vtracer
npm install -g svgo
```

## Avatar Note

No portrait image is committed to `orca-bots`. If you want Sagi Haviv's portrait on your local Orca bot, fetch the CC BY-SA 4.0 portrait from Wikimedia Commons (`https://upload.wikimedia.org/wikipedia/commons/c/c8/Sagi_Haviv.png`) or his official CGH studio portrait locally, resize to 512x512 PNG, upload via Orca's **Edit bot avatar -> Upload**, and delete the temporary file.
