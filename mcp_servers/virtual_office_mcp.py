"""Zero-dependency MCP App server for ShoweeMotion Virtual Office.

Exposes:
- Tool `open_virtual_office` (with `aux_pane` + `global` UI entrypoints -> `ui://virtual-office/app.html`)
- App-only tools (`app_get_office_state`, `app_save_board_task`, `app_submit_approval`)
- Resource `ui://virtual-office/app.html` (`text/html;profile=mcp-app`)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.office_state import (
    APPROVAL_PATH,
    BOARD_PATH,
    OFFICE_STATE_PATH,
    _read_json,
    default_approval,
    default_office_state,
    ensure_initialized,
    ensure_server,
    set_approval,
    upsert_task,
)

APP_URI = "ui://virtual-office/app.html"
UI_HTML_PATH = ROOT_DIR / "apps" / "virtual-office" / "index.html"


def _get_bundle() -> dict[str, Any]:
    ensure_initialized()
    return {
        "office_state": _read_json(OFFICE_STATE_PATH, default_office_state()),
        "board": _read_json(BOARD_PATH, []),
        "approval": _read_json(APPROVAL_PATH, default_approval()),
    }


TOOLS: list[dict[str, Any]] = [
    {
        "name": "open_virtual_office",
        "title": "Virtual Office",
        "description": "Open the ShoweeMotion 2D RPG Virtual Office & Backlog Control Center.",
        "inputSchema": {"type": "object", "properties": {}},
        "_meta": {
            "ui": {"resourceUri": APP_URI},
            "com.google.antigravity/ui": {
                "entrypoints": [
                    {"type": "aux_pane", "title": "Virtual Office"},
                    {"type": "global", "title": "Virtual Office"},
                ]
            },
        },
    },
    {
        "name": "app_get_office_state",
        "description": "Read current Virtual Office state, backlog board, and Phase 4 approval status.",
        "inputSchema": {"type": "object", "properties": {}},
        "_meta": {"ui": {"visibility": ["app"]}},
    },
    {
        "name": "app_save_board_task",
        "description": "Create or update a backlog task in .content/board.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "title": {"type": "string"},
                "assignee": {"type": "string"},
                "platform": {"type": "string"},
                "status": {"type": "string"},
                "progress": {"type": "integer"},
                "note": {"type": "string"},
            },
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
    {
        "name": "app_submit_approval",
        "description": "Submit Phase 4 approval or revision feedback from the Virtual Office UI.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "enum": ["approved", "rejected", "pending", "none"]},
                "user_feedback": {"type": "string"},
            },
            "required": ["status"],
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
]


def handle_tool_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "open_virtual_office":
        srv = ensure_server()
        bundle = _get_bundle()
        return {
            "content": [{"type": "text", "text": f"Virtual Office active at {srv.get('url', 'http://127.0.0.1:4321')}"}],
            "structuredContent": bundle,
        }
    if name == "app_get_office_state":
        bundle = _get_bundle()
        return {"content": [{"type": "text", "text": json.dumps(bundle)}], "structuredContent": bundle}
    if name == "app_save_board_task":
        board = _read_json(BOARD_PATH, [])
        task_id = args.get("id") or f"TASK-{len(board) + 1:02d}"
        updated = upsert_task(
            task_id=task_id,
            title=args.get("title"),
            assignee=args.get("assignee"),
            platform=args.get("platform"),
            status=args.get("status"),
            progress=args.get("progress"),
            note=args.get("note"),
        )
        return {"content": [{"type": "text", "text": "Saved"}], "structuredContent": {"ok": True, "board": updated}}
    if name == "app_submit_approval":
        app = set_approval(status=args["status"], user_feedback=args.get("user_feedback"))
        return {"content": [{"type": "text", "text": "Updated"}], "structuredContent": {"ok": True, "approval": app}}
    raise ValueError(f"Unknown tool: {name}")


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "showeemotion-virtual-office", "version": "1.0.0"},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        result = handle_tool_call(params.get("name", ""), params.get("arguments") or {})
    elif method == "resources/list":
        result = {
            "resources": [
                {
                    "uri": APP_URI,
                    "name": "ShoweeMotion Virtual Office",
                    "mimeType": "text/html;profile=mcp-app",
                }
            ]
        }
    elif method == "resources/read":
        uri = params.get("uri")
        if uri != APP_URI:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown URI: {uri}"}}
        html = UI_HTML_PATH.read_text(encoding="utf-8") if UI_HTML_PATH.exists() else "<h1>Virtual Office missing</h1>"
        result = {
            "contents": [
                {
                    "uri": APP_URI,
                    "mimeType": "text/html;profile=mcp-app",
                    "text": html,
                    "_meta": {"ui": {"prefersBorder": False}},
                }
            ]
        }
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    if req_id is None:
        return None
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(req)
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(exc)}}
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
