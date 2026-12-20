# Project Nexus

Le hub de connaissance de tous mes projets. Il découpe chaque dépôt en méthodes et classes,
les relie par leurs **appels réels** (via [graphify](https://github.com/Graphify-Labs/graphify))
et par des **connexions neuronales** (similarité d'embeddings), puis s'en sert pour coder plus vite
et améliorer le code en continu.

```
             ┌──────────── nexus.toml (mes projets) ─────────────┐
             ▼                                                    ▼
   sync : clone / pull                          references.toml (dépôts GitHub d'inspiration)
             │
   extract : méthodes, classes (Python, Java, Dart, JS/TS, Kotlin, JS dans le HTML)
             │
   graphify : appels, héritage, sous-systèmes (tree-sitter, sans LLM)
             │
   embed : Ollama → fastembed → LSA (hors ligne)
             │
   ┌─────────┴─────────┬───────────────┬─────────────────┬───────────────┐
 search / similar    graph.html      report.md       nexus-graph.json   explore
 (langage naturel)  (3 vues)       (améliorations)   (graphify query)   (GitHub)
```

## Installation

```bash
git clone https://github.com/othmanealpro-crypto/project-nexus ~/project-nexus
cd ~/project-nexus && ./install.sh
nexus index            # clone les projets dans workspace/ et construit l'index
nexus graph --all      # puis ouvre reports/index.html (tableau de bord) ou reports/graph.html
```

Pour de meilleures connexions entre projets, lance Ollama avec `ollama pull nomic-embed-text`
(le hub le détecte tout seul). Sans Ollama, il utilise fastembed, et sinon LSA, qui marche hors
ligne mais relie surtout des méthodes au vocabulaire proche.

## Commandes

| Commande | Ce qu'elle fait |
|---|---|
| `nexus index` | synchronise les dépôts puis indexe tout |
| `nexus search "lire un pdf et le découper"` | recherche en langage naturel dans tous les projets |
| `nexus similar embed_text --other-projects` | jumeaux d'une méthode dans les autres projets |
| `nexus show PatientService.save` | code, appels, appelants, connexions |
| `nexus links --cross` | les connexions les plus fortes entre projets |
| `nexus graph --all` | graphe interactif (vue entre projets, connexions inter-projets, circuit de chaque projet) et tableau de bord |
| `nexus dashboard` | tableau de bord `reports/index.html` : une fiche par projet, stats, technos, matrice « qui ressemble à qui » |
| `nexus report` | rapport d'amélioration dans `reports/latest.md` |
| `nexus status` / `nexus add .` | le projet courant est-il dans le hub ? l'ajouter |
| `nexus stack` / `nexus explore --add 3` | technos détectées, dépôts GitHub publics avec la même stack |
| `nexus styles [slug] [-q mot]` | répertoire de styles frontend connus et de niche |
| `graphify path "A" "B" --graph data/nexus-graph.json` | chemin entre deux méthodes, même entre projets |

## Le skill Claude

`install.sh` relie `skill/project-nexus` dans `~/.claude/skills/`. Dans n'importe quel projet,
Claude :
1. vérifie si le projet est dans le hub et **te demande** s'il doit l'ajouter puis le segmenter ;
2. cherche si tu as déjà écrit quelque chose de proche avant d'écrire du nouveau code ;
3. lance une passe d'amélioration à partir du rapport quand tu le demandes ;
4. propose un style du répertoire `styles/` pour le frontend.

## Amélioration continue

Les améliorations ne partent jamais toutes seules : l'onglet **Améliorations** de `nexus serve`
liste les pistes (doublons, jumeaux entre projets, fonctions à découper, à documenter). Le bouton
« Lancer » ouvre Claude Code dans le dossier du projet avec la consigne, et il montre le diff avant
tout commit. « Copier la consigne » marche aussi sans serveur.


`.github/workflows/nexus.yml` tourne chaque lundi : il réindexe tous les projets avec fastembed,
régénère le rapport et les graphes, et les enregistre dans ce dépôt. Pour les dépôts privés
ajoute un secret `NEXUS_TOKEN` (un token GitHub en lecture seule sur tes dépôts).

## Réglages (`nexus.toml`)

- `[[project]]` : `name`, `repo` (owner/nom ou URL) ou `path` (dossier local), `tags`, `skip`.
- `[settings.embeddings]` : `backend = auto | ollama | fastembed | lsa`, modèles.
- `[settings.structure]` : `engine = auto | graphify | builtin`.
- `[settings.graph]` : `neighbors`, `threshold`, `cross_neighbors`, `cross_threshold`.

## Licences

vis-network (Apache-2.0 / MIT) est inclus dans `nexus/vendor/` pour que les graphes marchent hors ligne.

## L'interface unique

```bash
nexus serve            # ouvre http://127.0.0.1:8765 : projets, graphe, circuits, recherche, statistiques, améliorations, rapport, styles
nexus serve --refresh  # régénère d'abord graphe, circuits et tableau de bord
```

Raccourcis : `1` à `8` pour changer de section, `/` pour chercher. Sans serveur,
`reports/app.html` s'ouvre aussi en fichier, avec une recherche par mots.
