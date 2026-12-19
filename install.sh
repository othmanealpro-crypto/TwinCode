#!/usr/bin/env bash
# Installe la CLI `nexus`, graphify, et le skill Claude Code.
set -euo pipefail
cd "$(dirname "$0")"
HERE="$(pwd)"
python3 -m pip install --user -e ".[fastembed]" graphifyy
mkdir -p "$HOME/.claude/skills"
ln -sfn "$HERE/skill/project-nexus" "$HOME/.claude/skills/project-nexus"
SHELL_RC="$HOME/.zshrc"; [ -n "${BASH_VERSION:-}" ] && SHELL_RC="$HOME/.bashrc"
grep -q "NEXUS_HOME" "$SHELL_RC" 2>/dev/null || echo "export NEXUS_HOME=\"$HERE\"" >> "$SHELL_RC"
echo "Installé. Ouvre un nouveau terminal, puis : nexus index && nexus graph --all"
echo "Astuce : si Ollama tourne, 'ollama pull nomic-embed-text' donne de meilleures connexions."
