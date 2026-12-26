# Agent Video — Custom Antigravity Plugins & Flow MCP

Kumpulan custom Antigravity plugins, rules, dan **Flow MCP** server untuk produksi video, motion graphics (HyperFrames), generasi gambar/video Google Flow, dan distribusi konten lintas platform (YouTube & Facebook).

## Isi Repository

### 1. Custom Plugins (`plugins/`)

| Plugin | Subagent (`TypeName`) | Deskripsi | Skills |
| :--- | :--- | :--- | :--- |
| **`content-director`** | `content-director` (*Suhu*) | Leader agent yang meriset topik lintas platform, mendelegasikan produksi ke `youtube-producer` dan repurposing ke `facebook-producer`, serta berhenti sekali di Phase 4 review sebelum render & posting. | `cross-platform-sprint` |
| **`youtube-agent`** | `youtube-producer` (*Red*) | End-to-end YouTube producer (riset topik viral, high-CTR packaging, 16:9 + 3x 9:16 Shorts, thumbnail, scheduled upload via YouTube Data API v3, dan analisis YPP). | `youtube-create-post`, `youtube-analyze` |
| **`facebook-agent`** | `facebook-producer` (*Blue*) | Repurposing episode YouTube menjadi 6 post Facebook-native (1x 3m+ Video, 3x Reels, 2x Photo Stories) + scheduled posting & insights via Meta Graph API v27.0. | `facebook-repurpose-post`, `facebook-analyze` |
| **`video-agents`** | `creative-director`, `scriptwriter`, `motion-designer`, `video-engineer`, `video-qa` | Tim produksi video & motion graphics berbasis HyperFrames dari creative brief, script, storyboard, build, hingga frame-by-frame QA. | `video-init`, `production` |

### 2. Flow MCP (`flow-mcp/`) & Policy Rule (`rules/`)

- **`flow-mcp/`**: Local MCP server (`Node >= 22`, TypeScript, Playwright) untuk mengotomasi Google Flow (Nano Banana 2.1, `flow_agent_images` bulk generation, Veo video, voiceover/captions, dan assembly). Lihat [flow-mcp/README.md](flow-mcp/README.md) dan [flow-mcp/GETTING-STARTED.md](flow-mcp/GETTING-STARTED.md) untuk detail lengkap.
- **`rules/flow-mcp-policy.md`**: Global rule yang mewajibkan penggunaan `Nano Banana 2.1` dan `flow_agent_images` saat memakai Flow MCP.

### 3. Virtual Office (`apps/virtual-office/`, `scripts/`, `mcp_servers/`)

- **`apps/virtual-office/index.html`**: Live 2D/pixel Virtual Office dashboard (`http://127.0.0.1:4321`) untuk memantau aktivitas 6 karakter (`suhu`, `red`, `blue`, `research-bot`, `flow-bot`, `whisper-bot`), backlog episode, dan approval Phase 4.
- **`scripts/office_server.mjs` & `scripts/office_state.py`**: Server lokal dan CLI state/backlog manager (`.content/office_state.json`, `.content/board.json`, `.content/approval.json`).
- **`mcp_servers/virtual_office_mcp.py`**: Zero-dependency MCP App server (`ui://virtual-office/app.html`) jika ingin membuka Virtual Office langsung di pane Antigravity.

Menjalankan Virtual Office secara manual:
```bash
node scripts/office_server.mjs
# atau via Python state manager:
python3 -m scripts.office_state ensure-server
```
Lalu buka `http://127.0.0.1:4321` di browser.

### 4. Skills Video, Motion & 3D (`skills/`) — 40 Skills

- **Video & Motion (18):** `bang-motion`, `claude-animated-shorts`, `hyperframes`, `hyperframes-cli`, `hyperframes-helper`, `hyperframes-registry`, `kinetic-typography`, `line-art-animation`, `media-use`, `motion-design`, `rea-video`, `reverse-any-video`, `sakuga-vfx`, `shot-director`, `still-to-film`, `style-sampling`, `watch`, `zelva-clay-motion`
- **Blender 3D (9):** `blender-4stage`, `blender-anime-style`, `blender-character-artist`, `blender-comic-book-style`, `blender-director`, `blender-hand-painted-style`, `blender-hd-2d-style`, `blender-manga-style`, `blender-painterly-style`
- **Three.js / WebGL / WebGPU (13):** `threejs-animation`, `threejs-asset-pipeline`, `threejs-fundamentals`, `threejs-geometry`, `threejs-interaction`, `threejs-lighting`, `threejs-loaders`, `threejs-materials`, `threejs-performance`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-textures`

## Cara Install / Replicate (macOS & Linux)

1. **Clone repository ini:**
   ```bash
   git clone <REPO_URL>
   cd agent-video
   ```

2. **Jalankan installer:**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```
   Installer akan otomatis:
   - Menyalin 4 plugin ke `~/.gemini/config/plugins/`
   - Menyalin `rules/flow-mcp-policy.md` ke `~/.gemini/config/rules/`
   - Menyalin 40 skill video, motion & 3D ke `~/.gemini/config/skills/`
   - Menjalankan `npm install && npm run build` di `flow-mcp/`
   - Mendaftarkan server `flow` ke `~/.gemini/config/mcp_config.json`

   > **Opsi:**
   > - `--symlink`: Symlink plugin, rule & skills agar otomatis ter-update saat `git pull`.
   > - `--force`: Timpa file lama tanpa konfirmasi.
   > - `--skip-skills`: Lewati instalasi skills.
   > - `--skip-flow-mcp`: Lewati build & registrasi `flow-mcp`.

3. **Login Google Flow (pertama kali):**
   ```bash
   cd flow-mcp
   npm run login
   ```
   (Login di jendela Chrome yang terbuka untuk menyimpan sesi Google Flow secara lokal.)

4. **Aktifkan di Antigravity:**
   - Restart Antigravity (atau refresh daftar plugin di **Customizations -> Plugins**).
   - Pastikan keempat plugin (`content-director`, `youtube-agent`, `facebook-agent`, `video-agents`) dalam keadaan **Enabled**.

### Instalasi Manual (Windows / PowerShell)

1. Salin plugin & rule:
   ```powershell
   Copy-Item -Recurse -Force .\plugins\* "$env:USERPROFILE\.gemini\config\plugins\"
   Copy-Item -Force .\rules\flow-mcp-policy.md "$env:USERPROFILE\.gemini\config\rules\"
   ```
2. Build `flow-mcp`:
   ```powershell
   cd flow-mcp
   npm install
   npm run build
   ```
3. Tambahkan entri `flow` ke `%USERPROFILE%\.gemini\config\mcp_config.json` mengarah ke `...\flow-mcp\dist\index.js`.

## Prasyarat Eksternal (Opsional sesuai workflow)

- **Node.js `>= 22`** & **Google Chrome** untuk menjalankan `flow-mcp`.
- **HyperFrames skills** (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`) untuk workflow `video-agents`.
- **YouTube Data API v3 & Meta Graph API v27.0 credentials** di workspace proyek masing-masing (tidak disertakan di repo ini) apabila menjalankan upload/analytics otomatis.
