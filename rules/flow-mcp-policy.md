---
description: Mandatory policy whenever Flow MCP (GTAI-1/flow-mcp) is called or operated: always use Nano Banana 2.1 for image generation and use flow_agent_images (Flow Agent bulk mode) for multi-image generation.
trigger: always
---

# Flow MCP Image Generation & Bulk Batching Policy

Whenever **Flow MCP** (`flow` server at `flow-mcp/dist/index.js`) is called or operated in any project:

1. **Always Use Nano Banana 2.1 (`Nano Banana 2.1`) for Images**:
   - Every image generation via Flow MCP must use **Nano Banana 2.1** (never Nano Banana 3 or older variants).
   - If passing an explicit `model` parameter on image scenes, specify `"Nano Banana 2.1"` (or rely on `flow.ts`'s pinned `Nano Banana 2.1` default).

2. **Always Use Flow Agent Bulk Generation (`flow_agent_images`)**:
   - Whenever generating 2 or more stills/keyframes, **always use `flow_agent_images`** (Flow's Agent mode parallel batching, up to 50 scenes per batch, 0 credits) instead of queuing one-by-one `flow_generate` image calls.
   - Attach shared characters/locations/props via `references` and per-scene mappings via `scene_references` so the entire batch stays on-model while minimizing production time and cost.
