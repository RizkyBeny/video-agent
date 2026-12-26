---
name: blender-4stage
description: >-
  Build and render stylized 3D hero props, characters, or dioramas in Blender 4.2 Cycles
  (Metal GPU + OIDN + AgX + FOG_GLOW) using the disciplined 4-stage workflow:
  Stage 1 Clay Blockout -> Stage 2 PBR & Micro-Weathering -> Stage 3 3-Point Studio Lighting
  -> Stage 4 Topology Audit & Final Render + 4-panel contact sheet.
  Use when the user asks to model or render a 3D prop, weapon, character, mascot, product,
  or hero scene in Blender, or mentions "blender-4stage" / "4-stage 3D".
---

# Blender 4-Stage Hero Modeling & Look-Dev Skill

Battle-tested workflow for producing studio-grade 3D props, characters, and miniature scenes
headless via **Blender 4.2.23 LTS** (`~/Applications/Blender.app/Contents/MacOS/Blender`)
with **Cycles Metal GPU**, **Intel Embree**, **OpenImageDenoise**, **AgX**, and **`FOG_GLOW`** bloom.

Use the reusable Python helpers in [references/blender_helpers.py](references/blender_helpers.py)
when bootstrapping a new build script.

---

## 4-Stage Pipeline (Never Skip Visual Inspection!)

Run every project in its own subfolder (e.g. `<workspace>/blender-4stage-<subject>/`)
with a single deterministic Python script `build_4stage_<subject>.py`.

| Stage | Output File | Goal | Default Samples |
| :--- | :--- | :--- | :--- |
| **1. Blockout** | `stage1_blockout.png` | Pure neutral clay gray (`0.60, 0.61, 0.63`, `Roughness=0.65`) silhouette & proportions | `48 spp` |
| **2. PBR & Wear** | `stage2_pbr.png` | `Principled BSDF` + `ShaderNodeAmbientOcclusion` crevice dirt + `ShaderNodeBevel` + procedural `Noise`/`Voronoi` roughness & bump | `64 spp` |
| **3. Lighting** | `stage3_lighting.png` | Dark seamless cyclorama sweep + warm Key + cool Fill + crisp Rim lights + optical DoF | `64 spp` |
| **4. Audit & Final** | `stage4_final.png` | `bmesh` cleanup (`remove_doubles`, `recalc_face_normals`, `non_manifold_edges` report) + `AgX - Medium High Contrast` + restrained `FOG_GLOW` | `128 spp` |

After rendering all 4 PNGs, stitch a 4-panel horizontal contact sheet:

```bash
ffmpeg -y \
  -i stage1_blockout.png -i stage2_pbr.png -i stage3_lighting.png -i stage4_final.png \
  -filter_complex "[0:v]scale=480:480[s1];[1:v]scale=480:480[s2];[2:v]scale=480:480[s3];[3:v]scale=480:480[s4];[s1][s2][s3][s4]hstack=inputs=4" \
  -q:v 2 <subject>_4stage_sheet.jpg
```

---

## Execution Checklist

1. **Setup Cycles Metal GPU + AgX**
   - `scene.cycles.device = "GPU"` with `METAL` compute device fallback to `CPU`.
   - `use_adaptive_sampling = True`, `adaptive_threshold = 0.02`.
   - `use_denoising = True`, `denoiser = "OPENIMAGEDENOISE"`, `denoising_input_passes = "RGB_ALBEDO_NORMAL"`.
   - `view_transform = "AgX"`, `look = "AgX - Medium High Contrast"`, `exposure = 0.0`.
   - Resolution default: `960x960` for props/characters, `1280x720` for wide dioramas.
2. **Geometry Rules (Zero Floating / Clipping Parts)**
   - For articulated limbs/tubes between two joints, **always** use `make_limb_between(p1, p2, r1, r2)` instead of manually guessing Euler angles — guarantees zero floating hands/gloves/wrists.
   - For NURBS curves converted to mesh (`GuardArm`, `Antenna`, `SmileArc`), create a **new** mesh object from `bpy.data.meshes.new_from_object(eval_obj)` and unlink/remove the original Curve object (never assign a Mesh datablock onto a Curve object).
   - Keep decorative frames/bezels (e.g. helmet visor rim, collar ring) cleanly proud of the underlying sphere/body so they never break from Z-clipping.
   - Ground characters/props firmly on `z = 0` or on a beveled studio pedestal.
3. **Material Rules (Anti-Plastic Look)**
   - Never use flat single-color `Principled BSDF`.
   - Combine `ShaderNodeTexCoord(Object)` → `Noise`/`Voronoi` → `MapRange` roughness breakup + `ShaderNodeAmbientOcclusion` darkening + `ShaderNodeBevel` micro-edge normal catch.
   - For ceramic/painted hero surfaces, add `Coat Weight = 0.35–0.45`, `Coat Roughness = 0.10–0.14`.
   - For translucent glass/visors over glowing elements, mix `Principled BSDF` (`Transmission Weight=0.80`, `IOR=1.52`) with `Glossy BSDF` via `LayerWeight(Facing)`.
4. **Lighting & Bloom Restraint**
   - Use a curved dark cyclorama sweep (`Base Color = (0.028, 0.034, 0.050)`, `Roughness = 0.72`).
   - Balance Key (`210W` warm), Fill (`95W` cool slate-blue), RimL (`230W` crisp cool-white), RimR (`145W` subtle warm accent).
   - Set `CompositorNodeGlare(FOG_GLOW)` to `threshold = 2.2`, `mix = -0.55` so glow stays strictly on emissive LEDs/eyes/beacons and never halos bright white ceramic surfaces.
5. **Mandatory Visual Inspection**
   - Run `read_file` on both `<subject>_4stage_sheet.jpg` and `stage4_final.png` **before** replying.
   - Verify: silhouette readability, zero detached joints, unbroken bezels/frames, clean highlights, grounded shadows.
   - Fix issues and re-render before reporting completion.
6. **Report Exact Output**
   - Link `*_4stage_sheet.jpg`, `stage4_final.png`, `stage1–3`, `.blend`, and `.py` with clickable `file://` URLs.
   - Include exact `TOPOLOGY_AUDIT: parts=... verts=... faces=... non_manifold_edges=...`.

---

## Verified Local Environment Notes

- **Blender binary:** `~/Applications/Blender.app/Contents/MacOS/Blender` (`4.2.23 LTS`, macOS `arm64`).
- **Camera FOV gotcha:** `cam_data.angle` is **horizontal** FOV (`41.5°` horizontal ≈ `24°` vertical at 16:9). For portraits/hero props, `lens = 52–58mm` gives clean minimal distortion.
- **Axis conversion:** Blender is **Z-up**; Three.js Y-up `(x, y, z)` maps to `(x, -z, y)`.
- **MCP (optional interactive mode):** `mcp-for-blender` (`ahujasid/blender-mcp`) is configured with `DISABLE_TELEMETRY=true` and `--python cpython-3.12-macos-aarch64-none` for native arm64 wheels.
