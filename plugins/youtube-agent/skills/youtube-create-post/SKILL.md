---
name: youtube-create-post
description: Auto-create a complete Tier-1 YouTube episode (16:9 Long-Form + 3x 9:16 Shorts + High-CTR thumbnails) using Flow MCP Nano Banana 2.1, Charon VO + Whisper sync, and schedule upload via YouTube Data API v3.
---

# YouTube Auto Create & Post (`red` / `youtube-agent`)

Use this skill whenever the user asks **`red`** (`youtube-producer` / `youtube-agent`) to create, render, and post/schedule a new YouTube episode.

> **Locked Template Mandate (`ep01-harrison-okene`):** All episodes are **temporarily locked** to the `ep01-harrison-okene` pipeline (`modules/zelva_cartoon_engine` `16:9` center-safe + `date-card` + Whisper word-synced yellow captions + Flow MCP `Nano Banana 2.1` 32+ stills + English `Charon` VO). Do **NOT** add or switch templates until the user explicitly creates and approves a new `/plan` with **`suhu`** (`content-director`).

## Workflow
1. **Viral Topic, Hook & Ultra-Engaging Clickbait Packaging (100% English / Indonesia-Free):**
   - Pick a high-CTR Tier-1 topic (e.g. *True Survival & Untold History* starting *in media res* in the first 30 seconds).
   - Every element (VO, `date-card`s, captions, thumbnail text, Title, Description, Tags) MUST be **100% natural Tier-1 English** with **zero Indonesian words or local references**.
   - Craft **ultra-engaging clickbait** (YPP-safe, story-accurate) for **Title**, **Description** (scroll-stopping first 2 lines + story cliffhanger + CTA), and **Tags** (15–25 Tier-1 high-intent + viral tags) for both the Long-Form video and all 3 Shorts.
2. **VO & Whisper Word Alignment:**
   - Generate English `Charon` VO (`modules/voiceover/tts_client.py`) and extract exact word timestamps (`modules/voiceover/align_whisper.py`).
   - Snap every shot boundary to actual Whisper word timestamps so `date-card`s and captions stay 100% synced.
3. **Keyframes via Flow MCP (`Nano Banana 2.1` ONLY, 0 Credits):**
   - Generate `16:9` center-safe keyframes via Flow MCP (`~/flow-mcp`, `model: "Nano Banana 2.1"`, `aspect_ratio: "16:9"`, `download_quality: "original"`, center 35% subject framing). **NEVER use `Nano Banana 3`** or built-in image generators.
4. **Phase 4 Contact Sheet Gate:**
   - Compile `scenes/<slug>/` via `scripts/build_global_episode.py` (`aspect_ratio="16:9"`).
   - Capture and inspect `16:9` + `9:16` crop contact sheets before final render.
5. **Render, Thumbnails & Scheduled Upload:**
   - Render `16:9` master + slice `3x 9:16 Shorts` (`crop=608:1080:656:0,scale=1080:1920`).
   - Generate High-CTR thumbnails (`<2MB` JPG) and upload all 4 videos via `.venv/bin/python -m scripts.upload_youtube --publish-at <UTC_ISO> --category 27` + `--set-thumbnail`.
   - Optimal Tier-1 publish windows (WIB): Long-Form `Sun 21:30 WIB` (`14:30Z`); Shorts `23:30 WIB` (`16:30Z`) or `05:30 WIB` (`22:30Z`).
