---
name: facebook-repurpose-post
description: Repurpose a youtube-agent episode into 6 Facebook-native posts (1x 3m+ Video, 3x Reels, 2x Photo Stories), preview captions/schedules, and schedule via Meta Graph API v27.0.
---

# Facebook Repurpose & Scheduled Auto-Post (`blue` / `facebook-agent`)

Use this skill whenever the user asks **`blue`** (`facebook-producer` / `facebook-agent`) to repurpose an episode and schedule posts on Facebook Page.

1. Build the 6-post pack (`2x Photo Story`, `3x Reels`, `1x 3m+ Video`) using `scripts/build_facebook_pack.py` (or equivalent episode pack builder) from existing `assets/projects/<slug>/` media produced by **`red`** (`youtube-agent`).
2. Ensure every post's **Title, Description/Caption, Tags/Hashtags, and on-screen text** are **100% natural Tier-1 English (strictly Indonesia-free)** and written in an **ultra-engaging clickbait** style (scroll-stopping 1-line hook, emotional stakes, curiosity gap, targeted viral hashtags, and a 2-option debate CTA).
3. Validate all timestamps (`10m–30d`) and run `--dry-run` via `scripts/publish_facebook_pack.py`.
4. Present `facebook_pack_preview.md` to the user for review.
5. On approval, run `.venv/bin/python -m scripts.publish_facebook_pack --execute` to schedule all posts via `FacebookPublisher` (`v27.0`).
