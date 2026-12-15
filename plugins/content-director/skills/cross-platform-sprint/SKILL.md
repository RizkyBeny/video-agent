---
name: cross-platform-sprint
description: End-to-end cross-platform execution workflow led by content-director: research YouTube & Facebook winners, delegate production to youtube-producer and repurposing to facebook-producer, pause once at Phase 4 review, then render & schedule both platforms.
---

# Cross-Platform Content Sprint (`suhu` / `content-director`)

Use this skill whenever **`suhu`** (`content-director`) is invoked to research, produce, and distribute a new episode across **YouTube** and **Facebook**.

## Execution Sequence

0. **Boot Virtual Office & Seed Backlog (Auto):**
   - Run `.venv/bin/python -m scripts.office_state ensure-server` and `.venv/bin/python -m scripts.office_state init-episode --slug <slug> --title "<Title>"`.
   - Update `.content/office_state.json` & `.content/board.json` at every transition (`research-bot`, `whisper-bot`, `flow-bot`, `red`, `blue`, `suhu`) and surface `http://127.0.0.1:4321` to the user.

1. **Cross-Platform Research & Topic Selection (Auto):**
   - Run `.venv/bin/python -m scripts.analyze_youtube` and `.venv/bin/python -m scripts.analyze_facebook` to inspect current winners, retention, and follower growth.
   - Run `search_web` for trending *True Survival & Untold History* stories performing on YouTube & Facebook Reels/Video.
   - Pick the **#1 winning topic** not yet in `assets/projects/`, and document the hook, target angles for YT vs FB, and 32+ shot outline.

2. **Delegate Production to `red` (`youtube-producer`):**
   - Invoke `youtube-producer` (**`red`**) via `invoke_subagent` to generate `Charon` English VO + Whisper `timestamps.json`, generate `16:9` center-safe keyframes via Flow MCP (`Nano Banana 2.1`), compile `scenes/<slug>/`, craft ultra-engaging clickbait YouTube titles/descriptions/tags, and capture Phase 4 `16:9` + `9:16` crop contact sheets.

3. **Delegate Repurposing to `blue` (`facebook-producer`):**
   - Once **`red`**'s episode assets & `shots_meta.json` are ready, invoke `facebook-producer` (**`blue`**) to build the 6-post Facebook pack (`2x Photo Stories`, `3x Reels`, `1x 3m+ Video`) with ultra-engaging clickbait titles, scroll-stopping descriptions, high-reach tags/hashtags, and debate CTAs, then validate schedules with `--dry-run`.

4. **Single Approval Gate (Phase 4):**
   - Present the `16:9` & `9:16` contact sheets + **`red` (YouTube)** & **`blue` (Facebook)** clickbait titles/descriptions/tags & schedule preview to the user and **wait for approval**.
   - Verify **zero Indonesian elements** appear anywhere in VO, `date-card`s, captions, thumbnails, titles, descriptions, tags, or CTAs (100% Tier-1 English only).

5. **Render & Dual-Platform Scheduled Post:**
   - Render `16:9` master + slice `3x 9:16 Shorts` + build High-CTR thumbnails.
   - Schedule all 4 YouTube videos (`scripts/upload_youtube.py` + `--set-thumbnail`) and all 6 Facebook posts (`scripts/publish_facebook_pack.py --execute`) in Tier-1 US/UK windows.
