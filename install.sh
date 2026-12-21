#!/usr/bin/env bash
# Installe Nexus : la CLI `nexus` dans un environnement virtuel, graphify, et le skill Claude Code.
set -euo pipefail
cd "$(dirname "$0")"
HERE="$(pwd)"

# 1. Un Python 3.11 ou plus récent
PY=""
for c in python3.13 python3.12 python3.11 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Nexus demande Python 3.11 ou plus récent."
  echo "macOS : brew install python@3.12   ·   Ubuntu : sudo apt install python3.12 python3.12-venv"
  exit 1
fi

# 2. Environnement virtuel local (.venv) et dépendances
"$PY" -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -e ".[fastembed]" graphifyy || .venv/bin/pip install -q -e .

# 3. Commande `nexus` disponible partout
mkdir -p "$HOME/.local/bin"
ln -sfn "$HERE/.venv/bin/nexus" "$HOME/.local/bin/nexus"
[ -x .venv/bin/graphify ] && ln -sfn "$HERE/.venv/bin/graphify" "$HOME/.local/bin/graphify"

# 4. Ta configuration (jamais suivie par git)
[ -f nexus.toml ] || cp nexus.example.toml nexus.toml

# 5. Le skill Claude Code
mkdir -p "$HOME/.claude/skills"
ln -sfn "$HERE/skill/project-nexus" "$HOME/.claude/skills/project-nexus"

# 6. Variables d'environnement
SHELL_RC="$HOME/.zshrc"; [ -n "${BASH_VERSION:-}" ] && [ ! -f "$HOME/.zshrc" ] && SHELL_RC="$HOME/.bashrc"
grep -q "NEXUS_HOME" "$SHELL_RC" 2>/dev/null || echo "export NEXUS_HOME=\"$HERE\"" >> "$SHELL_RC"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_RC" ;; esac

echo
echo "Nexus est installé."
echo "Ouvre un nouveau terminal, puis :"
echo "  cd ~/code/un-de-tes-projets && nexus add .     # ajoute un projet"
echo "  nexus index && nexus graph --all && nexus serve"
echo "Astuce : avec Ollama, 'ollama pull nomic-embed-text' donne de meilleures connexions."
