# Configuration

TwinCode lit deux fichiers à la racine du hub (`$TWINCODE_HOME`). Les deux sont ignorés par git : ils
décrivent tes projets et restent sur ta machine.

| Fichier | Rôle | Créé par |
|---|---|---|
| `twincode.toml` | Tes projets et les réglages | `install.sh` (copie de `twincode.example.toml`), puis `twincode add` |
| `references.toml` | Dépôts publics indexés pour t'en inspirer | `twincode explore --add N` |

Si `twincode.toml` n'existe pas, TwinCode prend les réglages par défaut de `twincode.example.toml`, sans
aucun projet.

## Où est le hub ?

TwinCode cherche son dossier dans cet ordre :

1. l'option `--home <dossier>` de la commande ;
2. la variable d'environnement `TWINCODE_HOME` (ajoutée à ton shell par `install.sh`), ou `NEXUS_HOME`
   sur une ancienne installation ;
3. le premier dossier parent qui contient un `twincode.toml` (ou un ancien `nexus.toml`) ;
4. le dossier du code de TwinCode.

Un ancien `nexus.toml` est lu tel quel tant qu'il n'y a pas de `twincode.toml` à côté.

## Les projets : `[[project]]`

```toml
[[project]]
name = "mon-api"                 # obligatoire, unique
repo = "mon-compte/mon-api"      # owner/nom GitHub, URL https ou git@...
branch = "develop"               # facultatif, branche à cloner
tags = ["python", "fastapi"]     # facultatif, affichés dans l'interface
skip = ["generated", "fixtures"] # facultatif, dossiers à ignorer

[[project]]
name = "mon-app"
path = "~/code/mon-app"          # dossier local, prioritaire sur repo
tags = ["flutter", "supabase"]
```

- Avec `repo` seul, `twincode sync` clone le dépôt dans `workspace/<name>` (clone léger, `--depth 1`)
  et le met à jour à chaque `twincode index`. Pour un dépôt privé, git utilise tes identifiants
  habituels (clé SSH ou gestionnaire d'identifiants).
- Avec `path`, le dossier est lu en place, jamais copié.
- `twincode add .` depuis un projet remplit tout ça pour toi. Il utilise le remote GitHub s'il en
  trouve un, sinon le chemin local (`--local` force le chemin local).

Dossiers toujours ignorés : `.git`, `node_modules`, `build`, `dist`, `target`, `.dart_tool`,
`.idea`, `__pycache__`, `.venv`, `venv`, `env`, `.gradle`, `Pods`, `ios`, `android`, `macos`,
`windows`, `linux`, `web`, `.next`, `coverage`, `vendor`, `graphify-out`, `workspace`.

## Les embeddings : `[settings.embeddings]`

```toml
[settings.embeddings]
backend = "auto"                          # auto | ollama | fastembed | lsa
ollama_model = "nomic-embed-text"
ollama_url = "http://localhost:11434"     # sinon $OLLAMA_HOST
fastembed_model = "BAAI/bge-small-en-v1.5"
lsa_dims = 192
```

| Backend | Qualité | Ce qu'il faut |
|---|---|---|
| `ollama` | La meilleure pour relier des projets écrits différemment | `ollama serve` et `ollama pull nomic-embed-text` |
| `fastembed` | Très bonne, sans serveur | `pip install fastembed` (fait par `install.sh`). Le modèle (~130 Mo) est téléchargé au premier usage |
| `lsa` | Correcte, surtout sur le vocabulaire | Rien : marche hors ligne |

`auto` prend Ollama s'il répond et a le modèle, sinon fastembed s'il est installé, sinon LSA.
Changer de backend demande un `twincode index` pour recalculer les vecteurs.

## La structure : `[settings.structure]`

```toml
[settings.structure]
engine = "auto"                    # auto | graphify | builtin
graphify_in_local_folders = false
```

- `graphify` relie les méthodes par leurs appels, l'héritage et les sous-systèmes (tree-sitter,
  sans LLM). `builtin` est l'extracteur intégré, plus simple. `auto` prend graphify s'il est
  installé.
- graphify écrit un dossier `graphify-out/` dans le projet analysé. Pour les projets en `path`
  local, c'est désactivé par défaut : mets `graphify_in_local_folders = true` pour l'autoriser.

## Le graphe : `[settings.graph]`

```toml
[settings.graph]
neighbors = 6          # voisins sémantiques gardés par méthode
threshold = 0.75       # similarité minimale (0.55 par défaut en LSA)
cross_neighbors = 2    # jumeaux gardés dans les AUTRES projets, par méthode
cross_threshold = 0.7  # similarité minimale entre projets (0.45 en LSA)
```

Baisse les seuils si tu vois trop peu de connexions, monte-les s'il y en a trop.

## `references.toml`

Écrit par `twincode explore --add N`. Même format que les projets, avec un nom préfixé `ref-` :

```toml
[[project]]
name = "ref-fastapi__full-stack-fastapi-template"
repo = "fastapi/full-stack-fastapi-template"
tags = ["python", "fastapi"]
```

Les références sont indexées comme les autres projets mais restent à part : `--no-refs` les exclut
de `search` et `similar`, et `twincode graph --refs` les inclut dans le graphe.

## Variables d'environnement

| Variable | Rôle |
|---|---|
| `TWINCODE_HOME` | Dossier du hub |
| `OLLAMA_HOST` | Adresse d'Ollama si elle n'est pas `http://localhost:11434` |
| `GITHUB_TOKEN` ou `GH_TOKEN` | Facultatif, pour `twincode explore` : relève la limite de l'API de recherche GitHub |
