# Dépannage

### `twincode: command not found`
Ouvre un nouveau terminal après `install.sh`. Sinon, vérifie que `~/.local/bin` est dans ton
`PATH` (`echo $PATH`) ou lance directement `~/twincode/.venv/bin/twincode`.

### J'avais installé une ancienne version (`nexus` ou `nox`)
Fais `git pull` puis relance `./install.sh` : il ajoute la commande `twincode`, garde `nexus` (et
`nox` s'il était à toi), remplace l'ancien lien du skill par `twincode` et garde ton `nexus.toml`
ou `nox.toml` tel quel. Ouvre ensuite un nouveau terminal.

### `TwinCode demande Python 3.11 ou plus récent`
macOS : `brew install python@3.12`. Ubuntu : `sudo apt install python3.12 python3.12-venv`.
Relance ensuite `./install.sh`.

### Le skill ne se déclenche pas
- Vérifie le lien : `ls -l ~/.claude/skills/twincode` doit pointer vers `skill/twincode`.
- Relance Claude Code après l'installation.
- Demande-le explicitement : « utilise mon hub TwinCode pour… ».

### Peu ou pas de connexions entre projets
Tu es probablement en LSA. `twincode index` affiche le backend utilisé. Installe fastembed
(`.venv/bin/pip install fastembed`) ou lance Ollama avec `ollama pull nomic-embed-text`, puis
`twincode index`. Tu peux aussi baisser `cross_threshold` (voir [configuration](configuration.md)).

### Le clone d'un dépôt privé échoue
`twincode sync` utilise `git` avec tes identifiants habituels. Vérifie que
`git clone <url>` marche dans un terminal. Sinon, ajoute le projet en dossier local :
`cd ~/code/mon-projet && twincode add . --local`.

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
$TWINCODE_HOME/data/nexus-graph.json`. Les identifiants complets du graphe sont longs.

### Le port 8765 est déjà pris
`twincode serve --port 8800`.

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
twincode index && twincode graph --all
```
