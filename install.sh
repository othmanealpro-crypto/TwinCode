#!/usr/bin/env bash
# Installe TwinCode : la commande `twincode` dans un environnement virtuel, graphify, et le skill Claude Code.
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
  echo "TwinCode demande Python 3.11 ou plus récent."
  echo "macOS : brew install python@3.12   ·   Ubuntu : sudo apt install python3.12 python3.12-venv"
  exit 1
fi

# 2. Environnement virtuel local (.venv) et dépendances
"$PY" -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip uninstall -q -y project-nexus nox-hub 2>/dev/null || true   # anciens noms du paquet
.venv/bin/pip install -q -e ".[fastembed]" graphifyy || .venv/bin/pip install -q -e .

# 3. Commande `twincode` (et les anciens alias `nox` et `nexus`) disponibles partout
BIN="$HOME/.local/bin"
mkdir -p "$BIN"
link_bin() {  # n'écrase jamais une commande du même nom qui vient d'ailleurs
  local name="$1" target="$HERE/.venv/bin/$1"
  if [ -e "$BIN/$name" ] && [ "$(readlink "$BIN/$name" 2>/dev/null)" != "$target" ]; then
    echo "  $BIN/$name existe déjà et ne vient pas de TwinCode : je n'y touche pas."
    return 1
  fi
  ln -sfn "$target" "$BIN/$name"
}
CMD=twincode
link_bin twincode || CMD=nexus
link_bin nox 2>/dev/null >/dev/null || true   # ancien nom, seulement s'il est libre
link_bin nexus || true
[ -x .venv/bin/graphify ] && { link_bin graphify || true; }

# 4. Ta configuration (jamais suivie par git). Un ancien nox.toml ou nexus.toml reste lu tel quel.
[ -f twincode.toml ] || [ -f nox.toml ] || [ -f nexus.toml ] || cp twincode.example.toml twincode.toml

# 5. Le skill Claude Code (et retrait des anciens liens nox / project-nexus s'ils venaient d'ici)
mkdir -p "$HOME/.claude/skills"
ln -sfn "$HERE/skill/twincode" "$HOME/.claude/skills/twincode"
for OLD in "$HOME/.claude/skills/nox" "$HOME/.claude/skills/project-nexus"; do
  if [ -L "$OLD" ] && case "$(readlink "$OLD")" in "$HERE"/*) true;; *) false;; esac; then rm "$OLD"; fi
done

# 6. Variables d'environnement
SHELL_RC="$HOME/.zshrc"; [ -n "${BASH_VERSION:-}" ] && [ ! -f "$HOME/.zshrc" ] && SHELL_RC="$HOME/.bashrc"
grep -q "TWINCODE_HOME" "$SHELL_RC" 2>/dev/null || echo "export TWINCODE_HOME=\"$HERE\"" >> "$SHELL_RC"
case ":$PATH:" in *":$BIN:"*) ;; *) grep -q '.local/bin' "$SHELL_RC" 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_RC" ;; esac

echo
echo "TwinCode est installé."
echo "Ouvre un nouveau terminal, puis :"
echo "  cd ~/code/un-de-tes-projets && $CMD add .     # ajoute un projet"
echo "  $CMD graph --all && $CMD serve"
echo "Astuce : avec Ollama, 'ollama pull nomic-embed-text' donne de meilleures connexions."
