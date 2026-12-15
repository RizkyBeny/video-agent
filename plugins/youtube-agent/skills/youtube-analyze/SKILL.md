---
name: youtube-analyze
description: Analyze live YouTube channel performance, YPP monetization progress (1,000 subs / 4,000 watch hours), Tier-1 geography, banned-free compliance, and recommend Top 3 next viral video concepts.
---

# YouTube Performance, Monetization & Banned-Free Analyzer (`youtube-agent`)

Use this skill whenever the user asks `youtube-agent` to analyze channel performance, monetization progress, or suggest the next viral video.

## Workflow
1. **Fetch Live Channel & Analytics Data:**
   - Run `.venv/bin/python -m scripts.analyze_youtube` inside the repo.
   - Review `ypp_progress` (`subscribers` vs `1,000`, `watch_hours_365d` vs `4,000`, `tier1_share_pct` for `US/GB/CA/AU`), `analytics` (`avg_view_pct`, `avg_view_duration_sec`, `top_countries`), and `videos` (views, likes, comments, scheduled `publish_at`).
2. **Banned-Free & YPP Originality Audit:**
   - Check upload cadence (`<= 1 Long-Form + 3 Shorts/week`), metadata accuracy, zero reused/scraped footage, custom thumbnails, and Whisper-synced educational narration.
3. **Top 3 Next Viral Video Recommendations:**
   - Identify which sub-theme, hook style, or Short had the highest engagement/retention, then propose **3 concrete next episode ideas** with high-CTR titles, 30s *in media res* hooks, and thumbnail concepts.
