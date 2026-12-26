---
name: zelva-clay-motion
description: Produce viral Zelva Studio-style hybrid 3D-clay + AI-video (or deterministic 2D-in-3D) animations using a structured 5-phase pipeline with an interactive sheet.html tracker, Whisper-first VO timing, Flow MCP Nano Banana 2.1 batch assets, matte grey 3D clay blocking references (Three.js/Blender), and HyperFrames assembly. Use when asked to make a "Zelva style", "3D clay + AI video", "hybrid 3D animation", or "sheet.html video workflow".
---

# Zelva Clay Motion — Hybrid 3D Clay + AI Video Pipeline

A disciplined 5-phase production skill for creating tactile, handcrafted-feeling 3D animations inspired by **Zelva Studio** and **Bang Tutorial**, upgraded for the `video-agent` stack.

> **Core Secret:** Pure 2D-to-video AI often looks *over-smooth / floaty*. Rendering a **matte grey 3D Clay blockout** (via Three.js or Blender) first and feeding **both the 3D Clay render + 2D Asset** as dual references locks camera geometry, depth, and tactile motion.

---

## Phase 0: Project Setup & `sheet.html` Tracker

1. Confirm from the user (if unspecified):
   - **Topic / Story** & **Language**
   - **Aspect Ratio:** `9:16` (`1080x1920`, Shorts/Reels) or `16:9` (`1920x1080`)
   - **Target Video Engine & Max Clip Duration:**
     - **Flow MCP (`flow_generate` / Veo):** ~8s per clip
     - **Seedance 2.0:** up to 15s per clip
     - **Muse Video 2:** up to 30s per clip
     - **Deterministic 2D-in-3D (no AI video):** use `claude-animated-shorts` + `threejs-*` + `hyperframes` (0 video credits)
2. Copy `templates/sheet-template.html` to `<project>/sheet.html` and populate it as each phase progresses so the user can review scripts, prompts, clay previews, and clip statuses in one interactive dashboard.

---

## Phase 1: Script, Intonation & Whisper-First VO

1. Write the spoken script with explicit delivery/intonation tags in square brackets (`[pause]`, `[whisper]`, `[emphasis]`, `[urgent]`) — compatible with ElevenLabs v4, Gemini Charon TTS, or `flow_narrate` (Kokoro).
2. Generate the voiceover **before** locking clip durations.
3. Run Whisper word-level alignment (`flow_captions` or `align_whisper.py`) to extract exact sentence/beat timestamps.
4. Split the timeline into shots whose durations fit the chosen video model's max clip limit (e.g. `4s–8s` or `8s–12s`), snapping every cut to actual word boundaries.

---

## Phase 2: Consistent 2D Asset Sheet (`flow_agent_images`, 0 Credits)

Generate all visual assets in **one batch** using **Flow MCP (`flow_agent_images`)** with **`Nano Banana 2.1`**:
- **Character Sheet(s):** Front, side, and 3/4 turnaround on clean neutral background.
- **Environments / Backgrounds:** Matching aspect ratio (`9:16` or `16:9`).
- **Hero Props & Thumbnail.**

Pass shared character/environment images via `references` and map per-shot dependencies via `scene_references` so every asset stays 100% on-model. Save assets with predictable names (`assets/char_main.png`, `assets/bg_01.png`, etc.) and link them in `sheet.html`.

---

## Phase 3: Matte Grey 3D Clay Blockout (The Secret Sauce)

For each shot, build a fast **matte grey 3D clay** scene (no textures, simple directional key + ambient fill, `MeshStandardMaterial({ color: 0xb8b8b8, roughness: 0.85, metalness: 0.05 })`):
- **Option A (Code / Three.js):** Follow `references/clay-blockout-threejs.md` (and `threejs-fundamentals`, `threejs-geometry`, `threejs-lighting`). Export still frames or short blocking clips.
- **Option B (Blender):** Use `blender-4stage` Stage 1 Clay Blockout to render clean clay stills/turntables.

Verify framing and camera motion in `sheet.html` before spending any video generation credits.

---

## Phase 4: Reference-to-Video Generation & Review Gate

For each shot in `sheet.html`:
1. Attach **both** the **3D Clay render** (for spatial/camera/motion structure) and the **2D Asset image** (for style, color, and character identity).
2. Prompt with explicit tactile/camera constraints (e.g., *"Stop-motion / handcrafted 3D feel, subtle stepped motion, locked to clay blockout perspective, no morphing"*).
3. Inspect every generated clip against the VO beat. Expect ~20–30% of AI video clips to need a single regeneration; flag and re-run only the misses.

---

## Phase 5: Final Assembly (`HyperFrames` / `flow_assemble`)

Assemble the approved clips + VO in **HyperFrames** (or `flow_assemble`):
- Sync video cuts to Whisper word timestamps.
- Add kinetic captions (`kinetic-typography` / `hyperframes-registry`), subtle camera punch on hooks, SFX (*whoosh*, *pop*, *foley*), and background music ducked under VO.
- Inspect contact sheet / rendered MP4 before delivery.
