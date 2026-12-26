# Matte Grey 3D Clay Blockout in Three.js

Use this minimal, deterministic Three.js setup to render **matte grey 3D clay** reference frames or short blocking videos for Phase 3 of `zelva-clay-motion`.

## Clay Material & Studio Lighting

```js
import * as THREE from 'three';

const clayMat = new THREE.MeshStandardMaterial({
  color: 0xb8b8b8,
  roughness: 0.85,
  metalness: 0.05,
});

// Soft studio clay lighting (shows clear form & shadows for AI video reference)
const hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 0.7);
const key = new THREE.DirectionalLight(0xfff5e6, 1.4);
key.position.set(5, 8, 6);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);

const rim = new THREE.DirectionalLight(0xdbe8ff, 0.45);
rim.position.set(-5, 4, -5);
```

## Camera & Aspect Ratio

- **9:16 Vertical (`1080x1920`):** `new THREE.PerspectiveCamera(38, 1080 / 1920, 0.1, 100)`
- **16:9 Landscape (`1920x1080`):** `new THREE.PerspectiveCamera(38, 1920 / 1080, 0.1, 100)`
- Keep subjects in the **center 60%** of the frame so AI video generators have breathing room for subtle camera drift without clipping heads or props.

## Tips for Zelva-Style Blocking

1. **Use simple primitives + rounded bevels** (`BoxGeometry`, `CylinderGeometry`, `SphereGeometry`, `CapsuleGeometry`) — AI video only needs clear silhouette, scale, and spatial depth.
2. **Avoid pure black shadows:** Keep `HemisphereLight` >= `0.6` so dark areas don't confuse the video model.
3. **Export 1–2 keyframes per shot** (start pose + end pose) or a 30fps blocking MP4 if using video-to-video / motion-reference.
