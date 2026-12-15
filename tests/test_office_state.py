from pathlib import Path

from mcp_servers.virtual_office_mcp import APP_URI, handle_request
from scripts.office_state import (
    AGENT_ROSTER,
    init_episode,
    set_approval,
    update_agent,
    upsert_task,
)


def test_init_and_update_office_state(tmp_path: Path) -> None:
    state = init_episode("ep02-andes-flight", "571 Days in the Andes", content_dir=tmp_path)
    assert state["episode_slug"] == "ep02-andes-flight"
    assert set(state["agents"].keys()) == set(AGENT_ROSTER.keys())
    assert state["agents"]["suhu"]["status"] == "working"
    assert state["agents"]["research-bot"]["status"] == "working"

    updated = update_agent(
        "red",
        status="working",
        bubble="Crafting high-CTR YouTube title",
        task_id="TASK-04",
        phase="assets",
        files=["scenes/ep02-andes-flight/"],
        content_dir=tmp_path,
    )
    assert updated["phase"] == "assets"
    assert updated["agents"]["red"]["status"] == "working"
    assert updated["agents"]["red"]["bubble"] == "Crafting high-CTR YouTube title"
    assert updated["activity_log"][0]["agent"] == "red"


def test_backlog_and_approval_flow(tmp_path: Path) -> None:
    init_episode("ep02-andes-flight", "571 Days in the Andes", content_dir=tmp_path)
    board = upsert_task("TASK-04", status="doing", progress=55, content_dir=tmp_path)
    task4 = next(t for t in board if t["id"] == "TASK-04")
    assert task4["status"] == "doing"
    assert task4["progress"] == 55

    board = upsert_task("TASK-04", status="done", content_dir=tmp_path)
    task4 = next(t for t in board if t["id"] == "TASK-04")
    assert task4["progress"] == 100

    approval = set_approval(
        status="pending",
        episode_slug="ep02-andes-flight",
        contact_sheets=["assets/projects/ep01-harrison-okene/ep01_okene_16x9_kf.png"],
        content_dir=tmp_path,
    )
    assert approval["status"] == "pending"
    assert approval["episode_slug"] == "ep02-andes-flight"


def test_mcp_app_manifest_and_resource() -> None:
    init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp is not None
    assert "tools" in init_resp["result"]["capabilities"]

    tools_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    assert tools_resp is not None
    tool_names = [t["name"] for t in tools_resp["result"]["tools"]]
    assert "open_virtual_office" in tool_names
    assert "app_save_board_task" in tool_names

    res_resp = handle_request(
        {"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": APP_URI}}
    )
    assert res_resp is not None
    html = res_resp["result"]["contents"][0]["text"]
    assert "ShoweeMotion" in html
