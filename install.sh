#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_PLUGINS_DIR="$SCRIPT_DIR/plugins"
SRC_RULES_DIR="$SCRIPT_DIR/rules"
FLOW_MCP_DIR="$SCRIPT_DIR/flow-mcp"

GEMINI_CONFIG_DIR="${GEMINI_CONFIG_DIR:-$HOME/.gemini/config}"
DEST_PLUGINS_DIR="${GEMINI_PLUGINS_DIR:-$GEMINI_CONFIG_DIR/plugins}"
DEST_RULES_DIR="${GEMINI_RULES_DIR:-$GEMINI_CONFIG_DIR/rules}"
MCP_CONFIG_FILE="$GEMINI_CONFIG_DIR/mcp_config.json"

MODE="copy"
FORCE=0
INSTALL_FLOW_MCP=1

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Install custom Antigravity video & content plugins, rules, and Flow MCP server.

Options:
  --symlink        Symlink plugins & rules instead of copying (great for git pull updates)
  --force          Overwrite existing plugin/rule files without prompting
  --skip-flow-mcp  Skip building flow-mcp and registering it in mcp_config.json
  -h, --help       Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --symlink)
      MODE="symlink"
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --skip-flow-mcp)
      INSTALL_FLOW_MCP=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

mkdir -p "$DEST_PLUGINS_DIR" "$DEST_RULES_DIR"

PLUGINS=(
  "content-director"
  "youtube-agent"
  "facebook-agent"
  "video-agents"
)

for plugin in "${PLUGINS[@]}"; do
  src="$SRC_PLUGINS_DIR/$plugin"
  dest="$DEST_PLUGINS_DIR/$plugin"

  if [[ ! -d "$src" ]]; then
    echo "Skipping missing plugin: $plugin" >&2
    continue
  fi

  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ "$FORCE" -eq 1 ]]; then
      rm -rf "$dest"
    else
      read -r -p "Plugin '$plugin' already exists at $dest. Overwrite? [y/N] " reply
      if [[ ! "$reply" =~ ^[Yy]$ ]]; then
        echo "Skipped $plugin"
        continue
      fi
      rm -rf "$dest"
    fi
  fi

  if [[ "$MODE" == "symlink" ]]; then
    ln -s "$src" "$dest"
    echo "Symlinked plugin: $plugin -> $dest"
  else
    cp -R "$src" "$dest"
    echo "Copied plugin: $plugin -> $dest"
  fi
done

# Install Flow MCP policy rule
if [[ -f "$SRC_RULES_DIR/flow-mcp-policy.md" ]]; then
  rule_src="$SRC_RULES_DIR/flow-mcp-policy.md"
  rule_dest="$DEST_RULES_DIR/flow-mcp-policy.md"
  if [[ -e "$rule_dest" || -L "$rule_dest" ]]; then
    if [[ "$FORCE" -eq 1 ]]; then
      rm -f "$rule_dest"
    else
      read -r -p "Rule 'flow-mcp-policy.md' already exists at $rule_dest. Overwrite? [y/N] " reply
      if [[ "$reply" =~ ^[Yy]$ ]]; then
        rm -f "$rule_dest"
      else
        echo "Skipped flow-mcp-policy.md"
        rule_src=""
      fi
    fi
  fi
  if [[ -n "$rule_src" ]]; then
    if [[ "$MODE" == "symlink" ]]; then
      ln -s "$rule_src" "$rule_dest"
      echo "Symlinked rule: flow-mcp-policy.md -> $rule_dest"
    else
      cp "$rule_src" "$rule_dest"
      echo "Copied rule: flow-mcp-policy.md -> $rule_dest"
    fi
  fi
fi

# Build & register Flow MCP server
if [[ "$INSTALL_FLOW_MCP" -eq 1 && -d "$FLOW_MCP_DIR" ]]; then
  if command -v npm >/dev/null 2>&1 && command -v node >/dev/null 2>&1; then
    echo ""
    echo "Building flow-mcp..."
    (cd "$FLOW_MCP_DIR" && npm install && npm run build)

    FLOW_ENTRY="$FLOW_MCP_DIR/dist/index.js"
    node -e '
      const fs = require("fs");
      const path = require("path");
      const configPath = process.argv[1];
      const flowEntry = process.argv[2];
      let cfg = {};
      if (fs.existsSync(configPath)) {
        cfg = JSON.parse(fs.readFileSync(configPath, "utf8"));
      }
      cfg.mcpServers = cfg.mcpServers || {};
      cfg.mcpServers.flow = {
        command: "node",
        args: [flowEntry],
        disabled: false
      };
      fs.mkdirSync(path.dirname(configPath), { recursive: true });
      fs.writeFileSync(configPath, JSON.stringify(cfg, null, 2) + "\n", "utf8");
    ' "$MCP_CONFIG_FILE" "$FLOW_ENTRY"
    echo "Registered 'flow' MCP server in $MCP_CONFIG_FILE"
  else
    echo "Warning: node/npm not found. Skipping flow-mcp build & registration." >&2
  fi
fi

echo ""
echo "Done! Installed to: $GEMINI_CONFIG_DIR"
echo "Next steps:"
echo "  1. If using Flow MCP for the first time, log in to Google Flow:"
echo "     cd \"$FLOW_MCP_DIR\" && npm run login"
echo "  2. Restart or refresh Antigravity if it is currently open."
echo "  3. Open Customizations -> Plugins in Antigravity and make sure all 4 plugins are enabled."
