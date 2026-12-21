# Confidentialité

Nexus a été pensé pour du code privé. Voici exactement ce qui est lu, stocké et envoyé.

## Ce qui est lu

- Les fichiers de code des projets listés dans `nexus.toml` (Python, Java, Kotlin, Dart,
  JavaScript, TypeScript, HTML), sauf les dossiers ignorés (voir [configuration](configuration.md)).
- Pour l'analyse d'architecture, en plus : les manifestes (`package.json`, `pyproject.toml`,
  `requirements.txt`, `pom.xml`, `build.gradle`, `pubspec.yaml`…), les fichiers SQL, les schémas
  Prisma et quelques fichiers de configuration (`application.properties`, `application.yml`,
  `docker-compose.yml`, `settings.py`).

## Ce qui n'est jamais lu

- Les fichiers `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.jks` et autres fichiers de clés.
- Dans les fichiers de configuration, seul le **type** de base de données est retenu
  (`postgresql`, `mysql`…), jamais l'URL, l'utilisateur ni le mot de passe.

Un test de la suite (`tests/test_architecture.py`) vérifie qu'une valeur placée dans un `.env`
n'apparaît jamais dans le rapport.

## Ce qui est stocké, et où

| Dossier ou fichier | Contenu | Suivi par git |
|---|---|---|
| `nexus.toml`, `references.toml` | La liste de tes projets | Non |
| `workspace/` | Les clones des dépôts listés en `repo` | Non |
| `data/` | L'index : méthodes, extraits de code, vecteurs, graphe | Non |
| `reports/` | Les pages HTML et le rapport d'amélioration | Non |

Ces fichiers contiennent des extraits de ton code. Ne les publie pas, ne les commite pas. Le
`.gitignore` du dépôt les exclut déjà, et le skill a pour règle de ne jamais les commiter.

## Ce qui est écrit hors du hub

- `install.sh` : le lien `~/.claude/skills/project-nexus`, les liens `nexus` et `graphify` dans
  `~/.local/bin`, et `NEXUS_HOME` (et le `PATH` si besoin) dans ton `.zshrc` ou `.bashrc`.
- graphify : un dossier `graphify-out/` dans les projets clonés dans `workspace/` (et dans tes
  dossiers locaux seulement si `graphify_in_local_folders = true`). graphify garde aussi son propre
  skill dans `~/.claude/skills/graphify` et le met à jour tout seul quand sa version change ;
  `GRAPHIFY_NO_AUTO_REFRESH=1` l'en empêche.

## Ce qui est envoyé en ligne

| Action | Ce qui part | Vers |
|---|---|---|
| `nexus sync` / `nexus index` | Un `git clone` ou `git pull` de tes dépôts | GitHub (ou ton hébergeur git) |
| `nexus explore` | Des mots-clés de technologies (`fastapi`, `supabase`…) | API de recherche GitHub |
| fastembed, premier usage | Le téléchargement du modèle | Hugging Face |
| Ollama | Le texte des méthodes à vectoriser | Ton Ollama local |

Aucun extrait de code ne part vers un service en ligne : les embeddings sont calculés sur ta
machine.

## Le serveur

`nexus serve` écoute sur `127.0.0.1` seulement. Les actions qui écrivent (comme « Lancer » une
amélioration) demandent un en-tête propre à l'interface, pour qu'une autre page web ouverte dans
ton navigateur ne puisse pas les déclencher.

## Publier ton propre fork

Si tu forkes Nexus pour le partager, vérifie que `git ls-files` ne liste ni `data/`, ni `reports/`,
ni `nexus.toml`, ni `workspace/`. Si l'un d'eux a été commité un jour, il reste dans l'historique :
il faut réécrire l'historique (par exemple avec `git filter-repo`) avant de rendre le dépôt public.
