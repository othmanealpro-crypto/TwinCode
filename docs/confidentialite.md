# Confidentialité

TwinCode a été pensé pour du code privé. Voici exactement ce qui est lu, stocké et envoyé.

## Ce qui est lu

- Les fichiers de code des projets listés dans `twincode.toml` (Python, Java, Kotlin, Dart,
  JavaScript, TypeScript, HTML), sauf les dossiers ignorés (voir [configuration](configuration.md)).
- Pour l'analyse d'architecture, en plus : les manifestes (`package.json`, `pyproject.toml`,
  `requirements.txt`, `pom.xml`, `build.gradle`, `pubspec.yaml`…), les fichiers SQL, les schémas
  Prisma et quelques fichiers de configuration (`application.properties`, `application.yml`,
  `docker-compose.yml`, `settings.py`).

## Ce qui n'est jamais lu

- Les fichiers `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.jks` et autres fichiers de clés.
- Dans les fichiers de configuration, seul le **type** de base de données est retenu
  (`postgresql`, `mysql`…), jamais l'URL, l'utilisateur ni le mot de passe.

- Les projets exclus (`exclude = true`) et les fichiers listés dans un `.twincodeignore`.
- Les clés et mots de passe écrits en dur dans le code : ils sont remplacés par `•••` avant
  l'indexation (voir [la configuration](configuration.md#les-secrets--settingsprivacy)).

Un test de la suite (`tests/test_architecture.py`) vérifie qu'une valeur placée dans un `.env`
n'apparaît jamais dans le rapport.

## Ce qui est stocké, et où

| Dossier ou fichier | Contenu | Suivi par git |
|---|---|---|
| `twincode.toml`, `references.toml` | La liste de tes projets | Non |
| `workspace/` | Les clones des dépôts listés en `repo` | Non |
| `data/` | L'index : méthodes, extraits de code, vecteurs, graphe | Non |
| `reports/` | Les pages HTML et le rapport d'amélioration | Non |

Ces fichiers contiennent des extraits de ton code. Ne les publie pas, ne les commite pas. Le
`.gitignore` du dépôt les exclut déjà, et le skill a pour règle de ne jamais les commiter.

## Ce qui est écrit hors du hub

- `install.sh` : le lien `~/.claude/skills/twincode`, les liens `twincode` et `graphify` dans
  `~/.local/bin`, et `TWINCODE_HOME` (et le `PATH` si besoin) dans ton `.zshrc` ou `.bashrc`.
- graphify : un dossier `graphify-out/` dans les projets clonés dans `workspace/` (et dans tes
  dossiers locaux seulement si `graphify_in_local_folders = true`). graphify garde aussi son propre
  skill dans `~/.claude/skills/graphify` et le met à jour tout seul quand sa version change ;
  `GRAPHIFY_NO_AUTO_REFRESH=1` l'en empêche.

## Ce qui est envoyé en ligne

| Action | Ce qui part | Vers |
|---|---|---|
| `twincode sync` / `twincode index` | Un `git clone` ou `git pull` de tes dépôts | GitHub (ou ton hébergeur git) |
| `twincode explore` | Des mots-clés de technologies (`fastapi`, `supabase`…) | API de recherche GitHub |
| fastembed, premier usage | Le téléchargement du modèle | Hugging Face |
| Ollama | Le texte des méthodes à vectoriser | Ton Ollama local |

TwinCode n'envoie aucun extrait de code vers un service en ligne : les embeddings sont calculés sur ta
machine.

**Et Claude ?** Quand le skill fait chercher Claude dans ton hub, les résultats qu'il lit (nom,
fichier, extrait de code) font partie de ta session Claude, comme un fichier qu'il ouvre. Un projet
que Claude ne doit pas voir (code client sous accord de confidentialité, par exemple) ne doit pas
être ajouté au hub.

## Le serveur

`twincode serve` écoute sur `127.0.0.1` seulement, et refuse toute requête dont l'en-tête `Host` n'est
pas `127.0.0.1` ou `localhost` : un site web malveillant ne peut donc pas lire ton index par
« DNS rebinding ». Les actions qui écrivent (comme « Lancer » une
amélioration) demandent un en-tête propre à l'interface, pour qu'une autre page web ouverte dans
ton navigateur ne puisse pas les déclencher.

## Publier ton propre fork

Si tu forkes TwinCode pour le partager, vérifie que `git ls-files` ne liste ni `data/`, ni `reports/`,
ni `twincode.toml`, ni `workspace/`. Si l'un d'eux a été commité un jour, il reste dans l'historique :
il faut réécrire l'historique (par exemple avec `git filter-repo`) avant de rendre le dépôt public.
