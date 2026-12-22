# Dépannage

### `nox: command not found`
Ouvre un nouveau terminal après `install.sh`. Sinon, vérifie que `~/.local/bin` est dans ton
`PATH` (`echo $PATH`) ou lance directement `~/nox/.venv/bin/nox`.

### `nox` lance un autre programme
Un outil Python de tests s'appelle aussi `nox`. S'il est déjà installé, `install.sh` ne l'écrase
pas et te le signale : utilise alors la commande `nexus`, qui fait exactement la même chose.

### J'avais installé l'ancienne version (`nexus`, skill `project-nexus`)
Fais `git pull` puis relance `./install.sh` : il ajoute la commande `nox`, garde `nexus`, remplace
le lien du skill `project-nexus` par `nox` et garde ton `nexus.toml` tel quel. Ouvre ensuite un
nouveau terminal.

### `Nox demande Python 3.11 ou plus récent`
macOS : `brew install python@3.12`. Ubuntu : `sudo apt install python3.12 python3.12-venv`.
Relance ensuite `./install.sh`.

### Le skill ne se déclenche pas
- Vérifie le lien : `ls -l ~/.claude/skills/nox` doit pointer vers `skill/nox`.
- Relance Claude Code après l'installation.
- Demande-le explicitement : « utilise mon hub Nox pour… ».

### Peu ou pas de connexions entre projets
Tu es probablement en LSA. `nox index` affiche le backend utilisé. Installe fastembed
(`.venv/bin/pip install fastembed`) ou lance Ollama avec `ollama pull nomic-embed-text`, puis
`nox index`. Tu peux aussi baisser `cross_threshold` (voir [configuration](configuration.md)).

### Le clone d'un dépôt privé échoue
`nox sync` utilise `git` avec tes identifiants habituels. Vérifie que
`git clone <url>` marche dans un terminal. Sinon, ajoute le projet en dossier local :
`cd ~/code/mon-projet && nox add . --local`.

### Un dossier `graphify-out/` apparaît dans mon projet
C'est graphify. Il n'écrit dans les dossiers locaux que si
`graphify_in_local_folders = true`. Ajoute `graphify-out/` au `.gitignore` du projet, ou passe
`engine = "builtin"`.

### graphify a modifié mon dossier `~/.claude/skills`
graphify installe son propre skill dans `~/.claude/skills/graphify` et le rafraîchit tout seul
quand sa version change. Pour l'en empêcher, ajoute `export GRAPHIFY_NO_AUTO_REFRESH=1` à ton
`.zshrc` ou `.bashrc`.

### `graphify explain` ne trouve rien (« No node matching »)
Donne le nom seul de la méthode ou de la classe : `graphify explain "OwnerController" --graph
$NOX_HOME/data/nexus-graph.json`. Les identifiants complets du graphe sont longs.

### Le port 8765 est déjà pris
`nox serve --port 8800`.

### « Lancer » une amélioration ne fait rien
Le bouton demande Claude Code (`claude` dans le `PATH`) et ouvre Terminal sur macOS ou le terminal
par défaut sur Linux. Sinon, utilise « Copier la consigne » et colle-la dans Claude Code.

### Le rapport d'architecture rate une route ou une table
L'analyse est statique. Les URL entièrement calculées à l'exécution et les routeurs générés
peuvent manquer. Ouvre une issue avec un petit extrait de code qui reproduit le cas : c'est
souvent un test et quelques lignes à ajouter.

### Repartir de zéro
```bash
rm -rf data reports      # l'index et les pages, pas ta config
nox index && nox graph --all
```
