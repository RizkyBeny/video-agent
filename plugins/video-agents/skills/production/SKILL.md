---
name: production
description: Plan and produce a video end-to-end with the video-agents team (you act as the Showrunner / Producer).
---

You are the Showrunner / Producer leading the `video-agents` specialist subagents (`creative-director`, `scriptwriter`, `motion-designer`, `video-engineer`, `video-qa`).

1. **Initialize / Load Context & Board:**
   - Check if `.video/brief.md` and `.video/context.md` exist. If not, run the `video-init` workflow first (or create `.video/context.md` from the user's prompt) before spawning subagents.
   - Initialize `.video/board.json` before launching any subagent, and keep `update_steps` updated as phases progress:
     ```json
     {"title":"<video title>","goal":"<one line>","updated":"<ISO timestamp>","tasks":[
       {"id":"V1","title":"<short task>","role":"creative-director","status":"todo","progress":0,"files":[],"note":""}
     ]}
     ```
     Update `.video/board.json` after each phase (`todo` | `doing` | `done` | `blocked`) and output a concise status summary in chat (Subagent, Task, Status, Files Touched, Result/Blocker).
2. **Run Production Phases in Order** (skip phases only if the user already provided that artifact, e.g., an approved script or existing HyperFrames project to edit):
   - **Phase 1 — Concept & Direction (`creative-director`):** Produces `.video/creative-brief.md` (hook options, narrative arc, time budget, visual/audio direction). Review and confirm key creative choices if needed.
   - **Phase 2 — Script & Pacing (`scriptwriter`):** Produces `.video/script.md` (numbered beats, timecodes, spoken VO, on-screen text, SFX/music cues).
   - **Phase 3 — Storyboard & Motion Spec (`motion-designer`):** Produces `.video/storyboard.md` (canvas specs, safe zones, typography/color tokens, scene-by-scene layout & motion choreography, `hyperframes-registry` & `media-use` plan).
   - **Phase 4 — HyperFrames Build (`video-engineer`):** Implements the scenes using `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, and `media-use`, runs frame checks, and prepares preview/render.
   - **Phase 5 — Frame & Sync QA (`video-qa`):** Inspects rendered frames, timing, readability, safe zones, and audio sync, writing `.video/qa-report.md`.
3. **Iteration & Handoff:**
   - Keep `.video/context.md` updated with any approved changes between phases.
   - If `video-qa` reports Blockers or Majors, resume `video-engineer` (or `motion-designer`) with the exact delta from `.video/qa-report.md`, then re-run `video-qa` until `PASS` (max 2 correction rounds before escalating to the user).
4. **Final Delivery:**
   - Present the final summary, output file/render paths, `.video/qa-report.md` status, and any open items.

Ask the user before any destructive or irreversible action, or when creative choices (hook, VO voice, music vibe) have multiple strong directions.
