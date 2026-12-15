import http from "node:http";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, "..");
const CONTENT_DIR = path.join(ROOT_DIR, ".content");
const UI_PATH = path.join(ROOT_DIR, "apps", "virtual-office", "index.html");
const PORT = Number(process.env.OFFICE_PORT || 4321);

const OFFICE_STATE_PATH = path.join(CONTENT_DIR, "office_state.json");
const BOARD_PATH = path.join(CONTENT_DIR, "board.json");
const APPROVAL_PATH = path.join(CONTENT_DIR, "approval.json");

const ALLOWED_ASSET_ROOTS = [
  path.join(ROOT_DIR, "assets", "projects"),
  path.join(ROOT_DIR, "output"),
  path.join(os.homedir(), ".gemini", "antigravity", "brain"),
];

function ensureFiles() {
  fs.mkdirSync(CONTENT_DIR, { recursive: true });
  if (!fs.existsSync(OFFICE_STATE_PATH)) {
    const now = new Date().toISOString();
    const initial = {
      episode_slug: "",
      episode_title: "Standby — Waiting for Suhu",
      phase: "idle",
      template_lock: "ep01-harrison-okene (16:9 center-safe, 100% English)",
      agents: {
        suhu: { id: "suhu", name: "Suhu", role: "Content Director", desk: "Center Executive Desk", accent: "#ff77a8", status: "idle", bubble: "Ready for next episode", current_task_id: null, files: [], updated_at: now },
        red: { id: "red", name: "Red", role: "YouTube Producer", desk: "Front-Left Studio Desk", accent: "#ff4d5a", status: "idle", bubble: "Standby for YT sprint", current_task_id: null, files: [], updated_at: now },
        blue: { id: "blue", name: "Blue", role: "Facebook Producer", desk: "Front-Right Distribution Desk", accent: "#4da6ff", status: "idle", bubble: "Standby for FB pack", current_task_id: null, files: [], updated_at: now },
        "research-bot": { id: "research-bot", name: "Research Bot", role: "YT/FB Trend & Analytics", desk: "Left Wall Desk", accent: "#e85d9e", status: "idle", bubble: "Trends ready", current_task_id: null, files: [], updated_at: now },
        "flow-bot": { id: "flow-bot", name: "Flow Bot", role: "Nano Banana 2.1 Keyframes", desk: "Right Wall Desk (Top)", accent: "#3dd6b5", status: "idle", bubble: "Flow MCP ready", current_task_id: null, files: [], updated_at: now },
        "whisper-bot": { id: "whisper-bot", name: "Whisper Bot", role: "Charon VO & Render", desk: "Right Wall Desk (Front)", accent: "#ffc845", status: "idle", bubble: "TTS & FFmpeg ready", current_task_id: null, files: [], updated_at: now },
      },
      activity_log: [],
      updated_at: now,
    };
    fs.writeFileSync(OFFICE_STATE_PATH, JSON.stringify(initial, null, 2) + "\n");
  }
  if (!fs.existsSync(BOARD_PATH)) {
    fs.writeFileSync(BOARD_PATH, "[]\n");
  }
  if (!fs.existsSync(APPROVAL_PATH)) {
    fs.writeFileSync(
      APPROVAL_PATH,
      JSON.stringify(
        {
          episode_slug: "",
          status: "none",
          contact_sheets: [],
          youtube_preview: {},
          facebook_preview: {},
          user_feedback: "",
          updated_at: new Date().toISOString(),
        },
        null,
        2
      ) + "\n"
    );
  }
}

function readJsonSafe(filePath, fallback) {
  try {
    return JSON.parse(fs.readFileSync(filePath, "utf-8"));
  } catch {
    return fallback;
  }
}

function atomicWriteJson(filePath, data) {
  const tmp = `${filePath}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data, null, 2) + "\n", "utf-8");
  fs.renameSync(tmp, filePath);
}

function getFullState() {
  ensureFiles();
  return {
    office_state: readJsonSafe(OFFICE_STATE_PATH, {}),
    board: readJsonSafe(BOARD_PATH, []),
    approval: readJsonSafe(APPROVAL_PATH, { status: "none" }),
  };
}

function sendJson(res, code, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(code, {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Cache-Control": "no-store",
  });
  res.end(body);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let raw = "";
    req.on("data", (chunk) => {
      raw += chunk;
      if (raw.length > 1024 * 1024) {
        reject(new Error("Body too large"));
      }
    });
    req.on("end", () => {
      try {
        resolve(raw ? JSON.parse(raw) : {});
      } catch (err) {
        reject(err);
      }
    });
    req.on("error", reject);
  });
}

const sseClients = new Set();
let broadcastTimer = null;

function broadcastState() {
  if (sseClients.size === 0) return;
  const payload = `data: ${JSON.stringify(getFullState())}\n\n`;
  for (const client of sseClients) {
    try {
      client.write(payload);
    } catch {
      sseClients.delete(client);
    }
  }
}

function scheduleBroadcast() {
  clearTimeout(broadcastTimer);
  broadcastTimer = setTimeout(broadcastState, 60);
}

ensureFiles();
fs.watch(CONTENT_DIR, { persistent: true }, (_eventType, filename) => {
  if (filename && filename.endsWith(".json")) {
    scheduleBroadcast();
  }
});

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);

  if (req.method === "OPTIONS") {
    res.writeHead(204, {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    });
    return res.end();
  }

  if (req.method === "GET" && (url.pathname === "/" || url.pathname === "/index.html")) {
    if (!fs.existsSync(UI_PATH)) {
      res.writeHead(404, { "Content-Type": "text/plain" });
      return res.end("Virtual Office UI not found.");
    }
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" });
    return res.end(fs.readFileSync(UI_PATH, "utf-8"));
  }

  if (req.method === "GET" && url.pathname === "/api/state") {
    return sendJson(res, 200, getFullState());
  }

  if (req.method === "GET" && url.pathname === "/api/events") {
    res.writeHead(200, {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
      "Access-Control-Allow-Origin": "*",
    });
    res.write(`data: ${JSON.stringify(getFullState())}\n\n`);
    sseClients.add(res);
    const keepAlive = setInterval(() => {
      try {
        res.write(": ping\n\n");
      } catch {
        clearInterval(keepAlive);
        sseClients.delete(res);
      }
    }, 15000);
    req.on("close", () => {
      clearInterval(keepAlive);
      sseClients.delete(res);
    });
    return;
  }

  if (req.method === "GET" && url.pathname === "/api/asset") {
    const rawPath = url.searchParams.get("path") || "";
    const resolved = path.isAbsolute(rawPath) ? path.resolve(rawPath) : path.resolve(ROOT_DIR, rawPath);
    const allowed = ALLOWED_ASSET_ROOTS.some((root) => resolved.startsWith(path.resolve(root)));
    if (!allowed || !fs.existsSync(resolved)) {
      res.writeHead(404);
      return res.end("Not found");
    }
    const ext = path.extname(resolved).toLowerCase();
    const mime =
      ext === ".png" ? "image/png" : ext === ".jpg" || ext === ".jpeg" ? "image/jpeg" : "application/octet-stream";
    res.writeHead(200, { "Content-Type": mime, "Cache-Control": "no-store" });
    return fs.createReadStream(resolved).pipe(res);
  }

  if (req.method === "POST" && url.pathname === "/api/board") {
    try {
      const body = await readBody(req);
      const board = readJsonSafe(BOARD_PATH, []);
      const now = new Date().toISOString();

      if (body.action === "delete" && body.id) {
        const filtered = board.filter((item) => item.id !== body.id);
        atomicWriteJson(BOARD_PATH, filtered);
        scheduleBroadcast();
        return sendJson(res, 200, { ok: true, board: filtered });
      }

      const taskId = body.id || `TASK-${String(board.length + 1).padStart(2, "0")}`;
      const idx = board.findIndex((item) => item.id === taskId);
      const nextStatus = body.status || (idx >= 0 ? board[idx].status : "todo");
      const nextProgress =
        body.progress !== undefined
          ? Math.max(0, Math.min(100, Number(body.progress)))
          : nextStatus === "done"
            ? 100
            : idx >= 0
              ? board[idx].progress
              : 0;

      const updated = {
        id: taskId,
        title: body.title ?? (idx >= 0 ? board[idx].title : taskId),
        assignee: body.assignee ?? (idx >= 0 ? board[idx].assignee : "suhu"),
        platform: body.platform ?? (idx >= 0 ? board[idx].platform : "cross"),
        status: nextStatus,
        progress: nextProgress,
        files: Array.isArray(body.files) ? body.files : idx >= 0 ? board[idx].files : [],
        note: body.note ?? (idx >= 0 ? board[idx].note : ""),
        updated_at: now,
      };

      if (idx >= 0) board[idx] = updated;
      else board.push(updated);

      atomicWriteJson(BOARD_PATH, board);
      scheduleBroadcast();
      return sendJson(res, 200, { ok: true, task: updated, board });
    } catch (err) {
      return sendJson(res, 400, { ok: false, error: String(err) });
    }
  }

  if (req.method === "POST" && url.pathname === "/api/approval") {
    try {
      const body = await readBody(req);
      const approval = readJsonSafe(APPROVAL_PATH, { status: "none" });
      const now = new Date().toISOString();
      approval.status = body.status || approval.status;
      if (body.user_feedback !== undefined) approval.user_feedback = body.user_feedback;
      approval.updated_at = now;
      atomicWriteJson(APPROVAL_PATH, approval);

      // Reflect approval decision onto suhu & activity log
      const office = readJsonSafe(OFFICE_STATE_PATH, null);
      if (office && office.agents && office.agents.suhu) {
        if (approval.status === "approved") {
          office.phase = "rendering";
          office.agents.suhu.status = "working";
          office.agents.suhu.bubble = "Phase 4 Approved! Rendering...";
        } else if (approval.status === "rejected") {
          office.agents.suhu.status = "waiting_approval";
          office.agents.suhu.bubble = "Revision requested by user";
        }
        office.agents.suhu.updated_at = now;
        office.updated_at = now;
        office.activity_log = [
          { ts: now, agent: "suhu", message: `User set Phase 4 approval -> ${approval.status}` },
          ...(office.activity_log || []),
        ].slice(0, 40);
        atomicWriteJson(OFFICE_STATE_PATH, office);
      }

      scheduleBroadcast();
      return sendJson(res, 200, { ok: true, approval });
    } catch (err) {
      return sendJson(res, 400, { ok: false, error: String(err) });
    }
  }

  res.writeHead(404, { "Content-Type": "text/plain" });
  res.end("Not Found");
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`ShoweeMotion Virtual Office listening at http://127.0.0.1:${PORT}`);
});
