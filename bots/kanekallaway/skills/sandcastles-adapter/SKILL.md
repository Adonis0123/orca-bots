---
name: sandcastles-adapter
description: Thin Orca adapter routing index for the MIT-licensed sandcastles-ai/plugins short-form video research skills and optional remote MCP server.
---

# Sandcastles Skills Adapter (Orca Runtime)

This thin adapter routes requests to the 15 MIT-licensed short-form research skills installed from `sandcastles-ai/plugins` (pinned via `upstream.json`) while keeping the bot fully usable even without a Sandcastles MCP subscription.

## Routing Map (Upstream Skills Installed Under `skills/`)

- **Single/Batch Video Teardown:** `analyze` (`skills/analyze/SKILL.md`), `analytics` (`skills/analytics/SKILL.md`)
- **Hook Discovery & Scoring:** `hooks-global`, `hooks-watchlist`, `rules`
- **Format & Topic Research:** `formats-global`, `formats-watchlist`, `topics`, `video-suggest`
- **Peer Watchlist Management:** `channels-search`, `channels-add`, `channels-suggest`, `channels-recap`, `videos-global`, `videos-watchlist`

## Orca Runtime Adaptation & Graceful Fallback

1. **Optional MCP Check:** The upstream skills call Sandcastles remote MCP tools (`https://mcp.sandcastles.ai/`). In Orca, connect it optionally via `orca bot tools add` / `orca bot tools connect sandcastles` using your own account OAuth (never store credentials in blueprint files).
2. **Offline / No-MCP Fallback:** If the `sandcastles` MCP tool is not connected, do **not** stall or ask for API keys. Apply the exact underlying diagnostic method directly from `SOUL.md` and `memory/casebook.md` (Triple Hook visual-audio-text alignment, 3-Step Hook Formula, Lock-In Zone, Metric Hierarchy, and manual 20-channel >=2% engagement / >=5x outlier math) to whatever script, URL transcript, or analytics snapshot the user pastes.
3. **Read-Only Discipline:** When analyzing a user's local video repository, inspect files via sibling reads or isolated Orca workers; never publish or alter platform state without explicit owner approval.
