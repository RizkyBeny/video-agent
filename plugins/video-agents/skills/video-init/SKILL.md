---
name: video-init
description: Create .video/brief.md and a starter .video/context.md describing the video project, format, aspect ratio, style, and assets for the video-agents team.
---

Create `.video/brief.md` and a starter `.video/context.md` in the current workspace so all `video-agents` subagents share the exact same production brief and constraints.

1. Inspect the workspace if an existing HyperFrames project or video assets already exist (`package.json`, `timeline.json`, `index.html`, `assets/`, `public/`, etc.).
2. Write `.video/brief.md` with only verified facts and user-provided requirements (mark `TODO: ask the user` for anything unknown):
   - **Project**: title and one-sentence purpose
   - **Format & Specs**: aspect ratio (`9:16`, `16:9`, `1:1`, etc.), resolution, fps, target duration
   - **Audience & Platform**: where it will be published (TikTok, Reels, YouTube, Landing Page, etc.) and language/tone
   - **Style & References**: visual mood, typography/color preferences, reference videos (`style-sampling` / `reverse-any-video` notes if any)
   - **Assets Available**: existing footage, logos, images, VO, music, or what needs to be generated via `media-use`
   - **Definition of Done**: preview only vs final MP4/render, resolution/quality gates
3. Write a starter `.video/context.md` kept under ~1,000 words:
   - **Goal**: one-sentence summary of the video deliverable
   - **Specs**: aspect ratio, resolution, fps, target duration
   - **Decisions**: approved choices so far
   - **Constraints**: brand-neutral or user-specified brand rules, safe zones, hard gates
   - **Workspace Map**: key HyperFrames files and asset paths (if any)
4. Show the user a short summary of `.video/brief.md` and `.video/context.md` and highlight any `TODO` items that need their input.
