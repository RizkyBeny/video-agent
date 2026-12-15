"""State & Backlog manager for the ShoweeMotion Virtual Office (.content/*.json).

Used by suhu (content-director), red (youtube-producer), and blue (facebook-producer)
to update live agent animations, speech bubbles, backlog cards, and Phase 4 approvals.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT_DIR / ".content"
OFFICE_STATE_PATH = CONTENT_DIR / "office_state.json"
BOARD_PATH = CONTENT_DIR / "board.json"
APPROVAL_PATH = CONTENT_DIR / "approval.json"
DEFAULT_PORT = int(os.environ.get("OFFICE_PORT", "4321"))

AGENT_ROSTER: dict[str, dict[str, str]] = {
    "suhu": {
        "name": "Suhu",
        "role": "Content Director",
        "desk": "Center Executive Desk",
        "accent": "#ff77a8",
    },
    "red": {
        "name": "Red",
        "role": "YouTube Producer",
        "desk": "Front-Left Studio Desk",
        "accent": "#ff4d5a",
    },
    "blue": {
        "name": "Blue",
        "role": "Facebook Producer",
        "desk": "Front-Right Distribution Desk",
        "accent": "#4da6ff",
    },
    "research-bot": {
        "name": "Research Bot",
        "role": "YT/FB Trend & Analytics",
        "desk": "Left Wall Desk",
        "accent": "#e85d9e",
    },
    "flow-bot": {
        "name": "Flow Bot",
        "role": "Nano Banana 2.1 Keyframes",
        "desk": "Right Wall Desk (Top)",
        "accent": "#3dd6b5",
    },
    "whisper-bot": {
        "name": "Whisper Bot",
        "role": "Charon VO & Render",
        "desk": "Right Wall Desk (Front)",
        "accent": "#ffc845",
    },
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def default_office_state() -> dict[str, Any]:
    now = _now_iso()
    agents = {}
    for agent_id, meta in AGENT_ROSTER.items():
        agents[agent_id] = {
            "id": agent_id,
            "name": meta["name"],
            "role": meta["role"],
            "desk": meta["desk"],
            "accent": meta["accent"],
            "status": "idle",
            "bubble": "Ready for next episode",
            "current_task_id": None,
            "files": [],
            "updated_at": now,
        }
    return {
        "episode_slug": "",
        "episode_title": "Standby — Waiting for Suhu",
        "phase": "idle",
        "template_lock": "ep01-harrison-okene (16:9 center-safe, 100% English)",
        "agents": agents,
        "activity_log": [],
        "updated_at": now,
    }


def default_approval() -> dict[str, Any]:
    return {
        "episode_slug": "",
        "status": "none",
        "contact_sheets": [],
        "youtube_preview": {},
        "facebook_preview": {},
        "user_feedback": "",
        "updated_at": _now_iso(),
    }


def ensure_initialized(content_dir: Path | None = None) -> dict[str, Path]:
    cdir = content_dir or CONTENT_DIR
    cdir.mkdir(parents=True, exist_ok=True)
    office_p = cdir / "office_state.json"
    board_p = cdir / "board.json"
    approval_p = cdir / "approval.json"

    if not office_p.exists():
        _atomic_write_json(office_p, default_office_state())
    if not board_p.exists():
        _atomic_write_json(board_p, [])
    if not approval_p.exists():
        _atomic_write_json(approval_p, default_approval())

    return {"office_state": office_p, "board": board_p, "approval": approval_p}


def init_episode(
    episode_slug: str,
    episode_title: str,
    seed_backlog: bool = True,
    content_dir: Path | None = None,
) -> dict[str, Any]:
    paths = ensure_initialized(content_dir)
    now = _now_iso()
    state = default_office_state()
    state["episode_slug"] = episode_slug
    state["episode_title"] = episode_title
    state["phase"] = "research"
    state["agents"]["suhu"]["status"] = "working"
    state["agents"]["suhu"]["bubble"] = f"Directing {episode_slug}"
    state["agents"]["research-bot"]["status"] = "working"
    state["agents"]["research-bot"]["bubble"] = "Scanning YT & FB winners..."
    state["activity_log"] = [
        {"ts": now, "agent": "suhu", "message": f"Started cross-platform sprint for {episode_slug}"}
    ]
    _atomic_write_json(paths["office_state"], state)

    if seed_backlog:
        backlog = [
            {
                "id": "TASK-01",
                "title": "YT & FB winner research + topic brief",
                "assignee": "research-bot",
                "platform": "cross",
                "status": "doing",
                "progress": 25,
                "files": [".content/research_brief.md"],
                "note": "100% English, Tier-1 True Survival / Untold History",
                "updated_at": now,
            },
            {
                "id": "TASK-02",
                "title": "English Charon VO + Whisper word alignment",
                "assignee": "whisper-bot",
                "platform": "youtube",
                "status": "todo",
                "progress": 0,
                "files": [f"assets/projects/{episode_slug}/vo/"],
                "note": "Must snap shots to timestamps.json",
                "updated_at": now,
            },
            {
                "id": "TASK-03",
                "title": "Flow MCP Nano Banana 2.1 16:9 keyframes (32+)",
                "assignee": "flow-bot",
                "platform": "youtube",
                "status": "todo",
                "progress": 0,
                "files": [f"assets/projects/{episode_slug}/keyframes/"],
                "note": "Center-safe 608x1080 framing, 0 credits",
                "updated_at": now,
            },
            {
                "id": "TASK-04",
                "title": "Compile 16:9 scene + 3x Shorts + clickbait metadata",
                "assignee": "red",
                "platform": "youtube",
                "status": "todo",
                "progress": 0,
                "files": [f"scenes/{episode_slug}/"],
                "note": "Locked ep01-harrison-okene template + High-CTR packaging",
                "updated_at": now,
            },
            {
                "id": "TASK-05",
                "title": "Build 6-post Facebook pack + clickbait captions",
                "assignee": "blue",
                "platform": "facebook",
                "status": "todo",
                "progress": 0,
                "files": [f"assets/projects/{episode_slug}/facebook_pack_preview.md"],
                "note": "Zero-regen repurpose + --dry-run check",
                "updated_at": now,
            },
            {
                "id": "TASK-06",
                "title": "Phase 4 Contact Sheet & Schedule Gate",
                "assignee": "suhu",
                "platform": "cross",
                "status": "todo",
                "progress": 0,
                "files": [".content/approval.json"],
                "note": "Pause for user approval before final render & upload",
                "updated_at": now,
            },
        ]
        _atomic_write_json(paths["board"], backlog)

    approval = default_approval()
    approval["episode_slug"] = episode_slug
    _atomic_write_json(paths["approval"], approval)
    return state


def update_agent(
    agent_id: str,
    status: str | None = None,
    bubble: str | None = None,
    task_id: str | None = None,
    phase: str | None = None,
    files: list[str] | None = None,
    content_dir: Path | None = None,
) -> dict[str, Any]:
    if agent_id not in AGENT_ROSTER:
        raise ValueError(f"Unknown agent '{agent_id}'. Valid: {', '.join(AGENT_ROSTER)}")

    paths = ensure_initialized(content_dir)
    state = _read_json(paths["office_state"], default_office_state())
    now = _now_iso()

    if phase is not None:
        state["phase"] = phase
    agent = state["agents"].setdefault(agent_id, {
        "id": agent_id,
        "name": AGENT_ROSTER[agent_id]["name"],
        "role": AGENT_ROSTER[agent_id]["role"],
        "desk": AGENT_ROSTER[agent_id]["desk"],
        "accent": AGENT_ROSTER[agent_id]["accent"],
        "status": "idle",
        "bubble": "",
        "current_task_id": None,
        "files": [],
        "updated_at": now,
    })

    if status is not None:
        agent["status"] = status
    if bubble is not None:
        agent["bubble"] = bubble
    if task_id is not None:
        agent["current_task_id"] = task_id
    if files is not None:
        agent["files"] = files
    agent["updated_at"] = now
    state["updated_at"] = now

    msg = bubble or f"status -> {agent['status']}"
    log = state.setdefault("activity_log", [])
    log.insert(0, {"ts": now, "agent": agent_id, "message": msg})
    state["activity_log"] = log[:40]

    _atomic_write_json(paths["office_state"], state)
    return state


def upsert_task(
    task_id: str,
    title: str | None = None,
    assignee: str | None = None,
    platform: str | None = None,
    status: str | None = None,
    progress: int | None = None,
    files: list[str] | None = None,
    note: str | None = None,
    content_dir: Path | None = None,
) -> list[dict[str, Any]]:
    paths = ensure_initialized(content_dir)
    board: list[dict[str, Any]] = _read_json(paths["board"], [])
    now = _now_iso()

    existing = next((item for item in board if item.get("id") == task_id), None)
    if existing is None:
        existing = {
            "id": task_id,
            "title": title or task_id,
            "assignee": assignee or "suhu",
            "platform": platform or "cross",
            "status": status or "todo",
            "progress": progress if progress is not None else 0,
            "files": files or [],
            "note": note or "",
            "updated_at": now,
        }
        board.append(existing)
    else:
        if title is not None:
            existing["title"] = title
        if assignee is not None:
            existing["assignee"] = assignee
        if platform is not None:
            existing["platform"] = platform
        if status is not None:
            existing["status"] = status
            if status == "done" and progress is None:
                existing["progress"] = 100
        if progress is not None:
            existing["progress"] = max(0, min(100, int(progress)))
        if files is not None:
            existing["files"] = files
        if note is not None:
            existing["note"] = note
        existing["updated_at"] = now

    _atomic_write_json(paths["board"], board)
    return board


def set_approval(
    status: str,
    episode_slug: str | None = None,
    contact_sheets: list[str] | None = None,
    youtube_preview: dict[str, Any] | None = None,
    facebook_preview: dict[str, Any] | None = None,
    user_feedback: str | None = None,
    content_dir: Path | None = None,
) -> dict[str, Any]:
    paths = ensure_initialized(content_dir)
    approval = _read_json(paths["approval"], default_approval())
    approval["status"] = status
    if episode_slug is not None:
        approval["episode_slug"] = episode_slug
    if contact_sheets is not None:
        approval["contact_sheets"] = contact_sheets
    if youtube_preview is not None:
        approval["youtube_preview"] = youtube_preview
    if facebook_preview is not None:
        approval["facebook_preview"] = facebook_preview
    if user_feedback is not None:
        approval["user_feedback"] = user_feedback
    approval["updated_at"] = _now_iso()
    _atomic_write_json(paths["approval"], approval)
    return approval


def is_server_running(port: int = DEFAULT_PORT) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=1.0) as resp:
            return resp.status == 200
    except Exception:
        return False


def ensure_server(port: int = DEFAULT_PORT) -> dict[str, Any]:
    ensure_initialized()
    url = f"http://127.0.0.1:{port}"
    if is_server_running(port):
        return {"running": True, "started": False, "url": url}

    server_script = ROOT_DIR / "scripts" / "office_server.mjs"
    if not server_script.exists():
        return {"running": False, "started": False, "error": f"Missing {server_script}", "url": url}

    log_path = CONTENT_DIR / "office_server.log"
    env = os.environ.copy()
    env["OFFICE_PORT"] = str(port)
    with open(log_path, "ab") as log_file:
        subprocess.Popen(
            ["node", str(server_script)],
            cwd=str(ROOT_DIR),
            env=env,
            stdout=log_file,
            stderr=log_file,
            start_new_session=True,
        )

    for _ in range(20):
        time.sleep(0.15)
        if is_server_running(port):
            return {"running": True, "started": True, "url": url}

    return {"running": False, "started": True, "url": url, "error": "Server did not respond in time"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage ShoweeMotion Virtual Office state & backlog")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-episode", help="Initialize episode state and seed backlog")
    p_init.add_argument("--slug", required=True)
    p_init.add_argument("--title", required=True)
    p_init.add_argument("--no-seed", action="store_true")

    p_agent = sub.add_parser("agent", help="Update a virtual office character state")
    p_agent.add_argument("agent_id", choices=list(AGENT_ROSTER.keys()))
    p_agent.add_argument("--status", choices=["idle", "working", "waiting_approval", "done", "error"])
    p_agent.add_argument("--bubble")
    p_agent.add_argument("--task-id")
    p_agent.add_argument("--phase")
    p_agent.add_argument("--files", nargs="*")

    p_task = sub.add_parser("task", help="Add or update a backlog task")
    p_task.add_argument("task_id")
    p_task.add_argument("--title")
    p_task.add_argument("--assignee", choices=list(AGENT_ROSTER.keys()))
    p_task.add_argument("--platform", choices=["cross", "youtube", "facebook"])
    p_task.add_argument("--status", choices=["todo", "doing", "done", "blocked"])
    p_task.add_argument("--progress", type=int)
    p_task.add_argument("--files", nargs="*")
    p_task.add_argument("--note")

    p_app = sub.add_parser("approval", help="Set Phase 4 approval gate payload")
    p_app.add_argument("--status", required=True, choices=["none", "pending", "approved", "rejected"])
    p_app.add_argument("--slug")
    p_app.add_argument("--sheets", nargs="*")
    p_app.add_argument("--feedback")

    p_srv = sub.add_parser("ensure-server", help="Start Virtual Office server if not already running")
    p_srv.add_argument("--port", type=int, default=DEFAULT_PORT)

    args = parser.parse_args()
    if args.cmd == "init-episode":
        res = init_episode(args.slug, args.title, seed_backlog=not args.no_seed)
        print(json.dumps({"ok": True, "episode_slug": res["episode_slug"]}))
    elif args.cmd == "agent":
        res = update_agent(
            args.agent_id,
            status=args.status,
            bubble=args.bubble,
            task_id=args.task_id,
            phase=args.phase,
            files=args.files,
        )
        print(json.dumps({"ok": True, "agent": res["agents"][args.agent_id]}))
    elif args.cmd == "task":
        board = upsert_task(
            args.task_id,
            title=args.title,
            assignee=args.assignee,
            platform=args.platform,
            status=args.status,
            progress=args.progress,
            files=args.files,
            note=args.note,
        )
        print(json.dumps({"ok": True, "count": len(board)}))
    elif args.cmd == "approval":
        res = set_approval(
            status=args.status,
            episode_slug=args.slug,
            contact_sheets=args.sheets,
            user_feedback=args.feedback,
        )
        print(json.dumps({"ok": True, "approval": res}))
    elif args.cmd == "ensure-server":
        res = ensure_server(port=args.port)
        print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
