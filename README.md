# Nox

**Un hub de connaissance local qui relie tous tes projets de code, et un skill Claude Code qui s'en sert pendant que tu codes.**

Nox découpe chacun de tes dépôts en méthodes et en classes, les relie par leurs appels réels et par
des connexions sémantiques (« ces deux fonctions font la même chose, dans deux projets différents »),
dessine l'architecture de chaque projet (écrans, API, services, base de données) et t'offre une
interface pour tout parcourir. Le skill Claude Code branche ce hub dans chacune de tes sessions :
avant d'écrire du code, Claude regarde si tu l'as déjà écrit ailleurs.

Tout tourne sur ta machine. Aucun code n'est envoyé en ligne.

> Nox est le nouveau nom de Project Nexus. La commande `nexus`, l'interface et le skill
> `project-nexus` gardent pour l'instant ce nom.

![Recherche dans tous les projets](docs/screenshots/recherche.jpg)

---

## Sommaire

- [Pourquoi Nexus](#pourquoi-nexus)
- [Le skill Claude Code](#le-skill-claude-code)
- [Aperçu de l'interface](#aperçu-de-linterface)
- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [Commandes](#commandes)
- [Configuration](#configuration)
- [Comment ça marche](#comment-ça-marche)
- [Confidentialité](#confidentialité)
- [Limites connues](#limites-connues)
- [Documentation détaillée](#documentation-détaillée)
- [Contribuer](#contribuer)
- [Licence et crédits](#licence-et-crédits)

---

## Pourquoi Nexus

Quand on a beaucoup de projets, on réécrit sans cesse les mêmes choses : une authentification JWT,
un client Supabase, un parseur de PDF, une pagination. Le code existe déjà quelque part, mais on ne
sait plus où. Nexus règle ça :

- **Retrouver** une méthode dans tous tes projets en langage naturel (« lire un pdf et le découper »).
- **Relier** les méthodes jumelles entre projets, pour réutiliser ou améliorer des deux côtés.
- **Comprendre** un projet d'un coup d'œil : quels écrans appellent quelles routes, quelles routes
  écrivent dans quelles tables.
- **Améliorer en continu** : doublons, fonctions trop longues, méthodes sans doc, avec une consigne
  prête à donner à Claude.
- **Styliser** une interface à partir d'un répertoire de styles et d'un atelier où l'on compose
  son propre style brique par brique.
- **S'inspirer** de dépôts GitHub publics qui utilisent la même stack.

Langages pris en charge : Python, Java, Kotlin, Dart, JavaScript, TypeScript (et le JS dans le HTML).

---

## Le skill Claude Code

Le dossier [`skill/project-nexus`](skill/project-nexus/SKILL.md) est un
[skill Claude Code](https://code.claude.com/docs/en/skills). `install.sh` le relie dans
`~/.claude/skills/`, et Claude le charge tout seul dans **n'importe quel projet**.

### À quoi il sert

Sans le skill, Claude ne voit que le projet ouvert. Avec lui, Claude connaît **tous** tes projets :
il peut te dire « tu as déjà écrit ça dans `mon-api/auth/jwt.py:42` » au lieu de réécrire la même
fonction une cinquième fois.

### Ce qu'il fait, concrètement

| Moment | Ce que Claude fait |
|---|---|
| **Au début d'une session** | Lance `nexus status`. Si le projet n'est pas encore dans le hub, il **te demande la permission** de l'ajouter. Tu dis oui : le projet est découpé en méthodes, indexé et relié aux autres. Tu dis non : il n'insiste pas. |
| **Avant d'écrire une fonction** | Cherche dans tous tes projets (`nexus search`, `nexus similar`). S'il trouve une méthode proche, il te la montre avec son fichier et sa ligne, et propose de la réutiliser ou de l'adapter. |
| **Avant une modification qui traverse plusieurs couches** | Lit l'architecture du projet (`nexus archi`) : écrans, routes, services, tables et leurs liaisons. |
| **Pour comprendre la structure** | Interroge le graphe avec graphify : chemin entre deux méthodes, même dans deux projets différents. |
| **Pendant un travail frontend** | Te propose un style du répertoire, lit sa fiche et applique ses variables CSS, sa typo et sa liste « À éviter ». |
| **Quand tu demandes une passe d'amélioration** | Prend **une** ligne du rapport, crée une branche, fait le plus petit changement, lance les tests et ouvre une PR. Il ne fusionne jamais lui-même. |
| **Pour s'inspirer** | Cherche des dépôts GitHub publics avec la même stack et peut les ajouter comme références indexées. |

### Ses règles

- Il ne modifie jamais un projet ni le hub sans ton accord.
- Une connexion sémantique est une piste, pas une preuve : il vérifie le code avant d'affirmer
  que deux fonctions font la même chose.
- Il ne commite jamais ton index, tes rapports ni ta liste de projets.

### Exemple

> **Toi :** ajoute une route qui génère un PDF de la facture
>
> **Claude :** Avant d'écrire, j'ai cherché dans ton hub. `facturation-api` a déjà
> `InvoicePdf.render()` (`src/pdf/invoice.py:18`) qui fait presque ça avec ReportLab.
> Je la reprends ici en l'adaptant à ton modèle `Order` ?

---

## Aperçu de l'interface

`nexus serve` ouvre une interface unique sur `http://127.0.0.1:8765`. Les captures ci-dessous
viennent d'un hub de démonstration construit avec trois dépôts publics
([full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template),
[spring-petclinic](https://github.com/spring-projects/spring-petclinic) et
[node-express-realworld-example-app](https://github.com/gothinkster/node-express-realworld-example-app)).

### Recherche
Recherche en langage naturel dans toutes les méthodes de tous les projets, avec filtres par projet
et par langage. Chaque résultat montre le code, ses appels et ses méthodes jumelles.
`Ctrl/⌘ K` ouvre une palette de commandes, `/` place le curseur dans la recherche.

### Suivi
L'état du hub : projets indexés, fraîcheur de l'index, connexions trouvées, pistes d'amélioration
en attente.

![Suivi](docs/screenshots/suivi.jpg)

### Projets
Une fiche par projet : technologies détectées, taille, méthodes, projets qui lui ressemblent.

![Projets](docs/screenshots/projets.jpg)

### Graphe et circuits
Le graphe montre les projets et les connexions entre eux. Chaque projet a aussi son **circuit** :
ses méthodes reliées par leurs appels et par leurs ressemblances.

![Circuit d'un projet](docs/screenshots/circuit.jpg)

### Rapport d'architecture
Pour chaque projet, un schéma en colonnes : **interface → API → services → données → base**.
Clique sur un élément pour surligner tout ce qui en dépend et tout ce dont il dépend. En dessous :
les routes de l'API, les tables avec leurs colonnes et leurs relations, et tous les éléments avec
leur fichier et leur ligne. « Copier pour Claude » met le rapport en Markdown dans le presse-papiers.

![Rapport d'architecture](docs/screenshots/rapport-architecture.jpg)

![Tables et relations](docs/screenshots/rapport-base.jpg)

### Améliorations
Les pistes du rapport d'amélioration : doublons internes, méthodes jumelles entre projets,
fonctions à découper, points chauds sans doc. Rien ne part tout seul : « Lancer » ouvre
Claude Code dans le dossier du projet avec la consigne, et « Copier la consigne » marche sans serveur.

![Améliorations](docs/screenshots/ameliorations.jpg)

### Styles : l'atelier
Trois étapes (la partie à styliser, l'ambiance, un style de départ parmi 43), puis un studio :
l'aperçu au centre, les parties à styliser en onglets au-dessus, et à droite le panneau Réglages
avec les briques (palette, typo, mise en page, cartes, boutons, graphiques, mouvement, effets…) et
un bouton pour copier le résultat en consigne prête pour Claude.

![Atelier : étapes](docs/screenshots/atelier-etapes.jpg)

![Atelier : studio](docs/screenshots/atelier-studio.jpg)

---

## Installation

### Prérequis

- **Python 3.11 ou plus récent** (`python3 --version`)
- **git**
- macOS ou Linux (sous Windows, passe par WSL)
- Facultatif : [Claude Code](https://code.claude.com/docs) pour le skill et le
  bouton « Lancer » des améliorations
- Facultatif : [Ollama](https://ollama.com) avec `nomic-embed-text` pour de meilleures
  connexions entre projets

### Installation en une commande

```bash
git clone https://github.com/othmanealpro-crypto/Nox ~/project-nexus
cd ~/project-nexus && ./install.sh
```

`install.sh` :

1. trouve un Python 3.11+ ;
2. crée un environnement virtuel `.venv` et installe Nexus, fastembed et
   [graphify](https://github.com/Graphify-Labs/graphify) ;
3. rend les commandes `nexus` et `graphify` disponibles partout (`~/.local/bin`) ;
4. crée ta configuration `nexus.toml` à partir de `nexus.example.toml` ;
5. relie le skill dans `~/.claude/skills/project-nexus` ;
6. ajoute `NEXUS_HOME` (et `~/.local/bin` au `PATH` si besoin) à ton `.zshrc` ou `.bashrc`.

Ouvre ensuite un nouveau terminal.

### Installation manuelle

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e ".[fastembed]" graphifyy
cp nexus.example.toml nexus.toml
ln -s "$PWD/skill/project-nexus" ~/.claude/skills/project-nexus
export NEXUS_HOME="$PWD"
```

Sans fastembed ni Ollama, Nexus fonctionne quand même avec LSA (hors ligne, sans modèle à
télécharger), mais relie surtout des méthodes au vocabulaire proche.

---

## Démarrage rapide

```bash
# 1. Ajoute tes projets (dossier local ou dépôt GitHub)
cd ~/code/mon-api   && nexus add .
cd ~/code/mon-app   && nexus add .
nexus add mon-compte/un-autre-depot          # cloné dans workspace/

# 2. Construis les vues
nexus graph --all       # graphe, circuits et tableau de bord
nexus report            # pistes d'amélioration

# 3. Ouvre l'interface
nexus serve             # http://127.0.0.1:8765
```

Ensuite, ouvre Claude Code dans n'importe quel projet : le skill prend le relais. Pour l'essayer,
demande-lui « est-ce que j'ai déjà écrit une fonction qui envoie un email ? ».

---

## Commandes

Toutes les commandes acceptent `--home <dossier>` pour viser un autre hub que `$NEXUS_HOME`.

### Gérer les projets

| Commande | Ce qu'elle fait |
|---|---|
| `nexus status` | Le dossier courant est-il dans le hub ? (JSON, utilisé par le skill) |
| `nexus add <dossier\|owner/repo>` | Ajoute un projet et l'indexe. Options : `--name`, `--tags`, `--local` (garde le chemin local), `--no-index` |
| `nexus sync` | Clone ou met à jour les dépôts GitHub de `nexus.toml` dans `workspace/` |
| `nexus index` | Synchronise puis indexe tous les projets. Options : `--project <nom>`, `--no-sync` |

### Chercher et relier

| Commande | Ce qu'elle fait |
|---|---|
| `nexus search "<texte>"` | Recherche en langage naturel. Options : `-k 8`, `--project`, `--lang`, `--no-refs`, `--json` |
| `nexus similar <méthode>` | Méthodes proches d'une méthode donnée. Options : `--other-projects`, `-k`, `--no-refs` |
| `nexus show <méthode>` | Code, appels, appelants et connexions d'une méthode |
| `nexus links` | Les connexions sémantiques les plus fortes. Options : `--cross` (entre projets seulement), `--project`, `-k` |

### Comprendre et améliorer

| Commande | Ce qu'elle fait |
|---|---|
| `nexus archi [projet]` | Architecture d'un projet en Markdown : écrans, routes, services, tables, liaisons |
| `nexus report` | Rapport d'amélioration dans `reports/latest.md` |
| `nexus stack` | Technologies détectées du projet courant |
| `nexus explore` | Dépôts GitHub publics avec la même stack. Options : `--project`, `--keywords`, `--min-stars`, `-k`, `--add 3` (les ajoute comme références) |

### Visualiser

| Commande | Ce qu'elle fait |
|---|---|
| `nexus serve` | Ouvre l'interface avec la recherche neuronale. Options : `--port`, `--no-open`, `--refresh` (régénère d'abord les vues) |
| `nexus graph --all` | Écrit `reports/graph.html`, un circuit par projet et le tableau de bord. Options : `--project`, `--refs`, `--out` |
| `nexus dashboard` | Tableau de bord seul (`reports/index.html`) |
| `nexus app` | Interface statique (`reports/app.html`), qui s'ouvre aussi sans serveur |
| `nexus styles [slug] [-q mot]` | Répertoire de styles frontend, ou la fiche d'un style |

### graphify

Le hub exporte `data/nexus-graph.json` au format graphify, enrichi des connexions sémantiques :

```bash
graphify path "login" "authenticate" --graph $NEXUS_HOME/data/nexus-graph.json
graphify explain "PdfService" --graph $NEXUS_HOME/data/nexus-graph.json
graphify query "où est gérée l'authentification ?" --graph $NEXUS_HOME/data/nexus-graph.json
```

Donne le nom seul de la méthode ou de la classe (`OwnerController`, `login`) : les identifiants
complets du graphe sont longs.

---

## Configuration

Tout se règle dans `nexus.toml` (créé par `install.sh`, jamais suivi par git) :

```toml
[settings.embeddings]
backend = "auto"            # auto | ollama | fastembed | lsa

[settings.structure]
engine = "auto"             # auto | graphify | builtin

[[project]]
name = "mon-api"
repo = "mon-compte/mon-api" # cloné dans workspace/
tags = ["python", "fastapi"]

[[project]]
name = "mon-app"
path = "~/code/mon-app"     # dossier local, jamais copié
skip = ["generated"]
```

Toutes les options sont décrites dans [docs/configuration.md](docs/configuration.md).

---

## Comment ça marche

```
        nexus.toml (tes projets)            references.toml (dépôts d'inspiration)
                 │                                     │
   sync ─────────┴──── clone / pull dans workspace/ ───┘   (les dossiers locaux sont lus en place)
                 │
   extract ───── méthodes et classes (Python, Java, Kotlin, Dart, JS/TS)
                 │
   graphify ──── appels, héritage, sous-systèmes (tree-sitter, sans LLM)
                 │
   embed ─────── Ollama → fastembed → LSA (hors ligne)
                 │
   architecture ─ écrans, routes, services, entités, tables et liaisons (analyse statique)
                 │
   ┌─────────────┼──────────────┬──────────────┬─────────────────┐
 search       graph.html     report.md      nexus serve      nexus-graph.json
 similar      circuits       (pistes)       (interface)      (graphify query)
```

1. **Extraction** : chaque fichier est découpé en méthodes et classes, avec leur code, leur
   signature et leur emplacement.
2. **Structure** : graphify (ou l'extracteur intégré) relie les méthodes par leurs appels réels.
3. **Embeddings** : chaque méthode devient un vecteur. Deux méthodes proches dans cet espace font
   probablement la même chose, même si elles ne se ressemblent pas mot pour mot.
4. **Architecture** : une analyse statique classe les fichiers en couches et suit les imports,
   les appels HTTP, les appels à la base et les clés étrangères. Détails dans
   [docs/architecture.md](docs/architecture.md).
5. **Vues** : graphe, circuits, rapport, interface, export graphify.

---

## Confidentialité

- **Tout reste local.** L'index (`data/`), les rapports (`reports/`), la liste de tes projets
  (`nexus.toml`) et les clones (`workspace/`) sont ignorés par git.
- **Aucun code n'est envoyé en ligne.** Les embeddings sont calculés sur ta machine (Ollama,
  fastembed ou LSA). Seul `nexus explore` interroge l'API publique de GitHub, avec des mots-clés
  de technologies.
- **Les secrets ne sont pas lus.** Les fichiers `.env*`, `*.pem`, `*.key` et autres clés sont
  ignorés par l'analyse d'architecture. Pour une base de données, seul son type est retenu.
- **Le serveur écoute sur `127.0.0.1`** uniquement.

Plus de détails dans [docs/confidentialite.md](docs/confidentialite.md).

---

## Limites connues

- L'analyse d'architecture est **statique** : elle lit le code sans l'exécuter. Une liaison
  marquée « déduit » est un rapprochement (même chemin d'URL), à vérifier dans le code.
- Les routes construites dynamiquement (URL entièrement calculées, routeurs générés) peuvent
  manquer.
- Avec LSA seul, les connexions entre projets reposent surtout sur le vocabulaire. Ollama ou
  fastembed donnent de bien meilleurs résultats.
- Le bouton « Lancer » des améliorations demande la commande `claude` et ouvre Terminal (macOS)
  ou le terminal par défaut (Linux).

---

## Documentation détaillée

| Page | Contenu |
|---|---|
| [docs/configuration.md](docs/configuration.md) | Toutes les options de `nexus.toml` et de `references.toml` |
| [docs/skill.md](docs/skill.md) | Le skill Claude Code en détail : déclencheurs, flux, personnalisation |
| [docs/architecture.md](docs/architecture.md) | Le rapport d'architecture : ce qui est détecté, par framework, et comment lire le schéma |
| [docs/styles.md](docs/styles.md) | Le répertoire de styles, l'atelier et les briques |
| [docs/confidentialite.md](docs/confidentialite.md) | Ce qui est lu, stocké, envoyé |
| [docs/depannage.md](docs/depannage.md) | Problèmes fréquents et solutions |

---

## Contribuer

Les contributions sont les bienvenues : un nouveau framework pour l'analyse d'architecture, un
langage pour l'extracteur, un style pour le répertoire. Lis [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
.venv/bin/pip install -e . pytest
.venv/bin/python -m pytest -q
```

---

## Licence et crédits

Nox est sous licence [MIT](LICENSE). Les composants tiers sont listés dans [NOTICE](NOTICE).

- [vis-network](https://github.com/visjs/vis-network) (Apache-2.0 / MIT) est inclus dans
  `nexus/vendor/` pour que les graphes marchent hors ligne.
- [graphify](https://github.com/Graphify-Labs/graphify) analyse la structure du code.
- Les briques de l'atelier reprennent des valeurs publiées par des projets libres (Primer, Tabler,
  Open Props, Tremor, Carbon, Radix Colors, Catppuccin, Nord, Dracula, 98.css, NES.css, shadcn/ui,
  daisyUI…). Chaque brique cite son dépôt et sa licence (MIT, Apache-2.0 ou OFL-1.1 pour les
  polices) dans [`styles/bricks.json`](styles/bricks.json).
