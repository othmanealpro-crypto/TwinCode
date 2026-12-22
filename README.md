<p align="center">
  <img src="docs/logo.png" width="88" alt="Logo de Nox">
</p>

<h1 align="center">Nox</h1>

<p align="center">
  <b>Tout ton code, relié. Et Claude qui s'en souvient.</b><br>
  Un hub local qui relie tous tes projets, et un skill Claude Code qui s'en sert pendant que tu codes.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-2f6fd6" alt="Licence MIT"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776ab" alt="Python 3.11+">
  <a href="https://github.com/othmanealpro-crypto/Nox/actions/workflows/tests.yml"><img src="https://github.com/othmanealpro-crypto/Nox/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="skill/nox/SKILL.md"><img src="https://img.shields.io/badge/Claude%20Code-skill-d97757" alt="Skill Claude Code"></a>
  <img src="https://img.shields.io/badge/100%25-local-12b886" alt="100 % local">
</p>

<p align="center">
  <a href="#en-30-secondes">Installer</a> ·
  <a href="#le-skill-claude-code">Le skill</a> ·
  <a href="#captures">Captures</a> ·
  <a href="#documentation">Documentation</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="docs/demo.gif" width="900" alt="Démo : recherche dans tous les projets, rapport d'architecture, circuit et atelier de styles">
</p>

Nox découpe chacun de tes dépôts en méthodes et en classes, les relie par leurs appels réels et
par leur sens (« ces deux fonctions font la même chose, dans deux projets différents »), dessine
l'architecture de chaque projet, de l'écran jusqu'à la table, et te donne une interface pour tout
parcourir.

Le skill Claude Code branche ce hub dans chacune de tes sessions : **avant d'écrire du code,
Claude regarde si tu l'as déjà écrit ailleurs.**

Nox tourne entièrement sur ta machine et n'envoie ton code nulle part. Seuls les extraits que
Claude lit pendant ta session passent par Claude, comme tout ce qu'il lit.

---

## En 30 secondes

```bash
git clone https://github.com/othmanealpro-crypto/Nox ~/nox
cd ~/nox && ./install.sh        # Python 3.11+, macOS ou Linux
cd ~/code/ton-projet && nox add . && nox serve
```

Ouvre ensuite Claude Code dans n'importe quel projet et demande :
« est-ce que j'ai déjà écrit une fonction qui envoie un email ? ».

---

## Sommaire

- [Pourquoi Nox](#pourquoi-nox)
- [Le skill Claude Code](#le-skill-claude-code)
- [Captures](#captures)
- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [Commandes](#commandes)
- [Configuration](#configuration)
- [Comment ça marche](#comment-ça-marche)
- [Confidentialité](#confidentialité)
- [FAQ](#faq)
- [Limites connues](#limites-connues)
- [Idées pour la suite](#idées-pour-la-suite)
- [Documentation](#documentation)
- [Contribuer](#contribuer)
- [Licence et crédits](#licence-et-crédits)

---

## Pourquoi Nox

Quand on a beaucoup de projets, on réécrit sans cesse les mêmes choses : une authentification
JWT, un client Supabase, un parseur de PDF, une pagination. Le code existe déjà quelque part, mais
on ne sait plus où. Et Claude, lui, ne voit que le projet ouvert.

| | Ce que Nox t'apporte |
|---|---|
| **Retrouver** | Une recherche en langage naturel dans toutes les méthodes de tous tes projets : « lire un pdf et le découper ». |
| **Relier** | Les méthodes jumelles entre projets, pour réutiliser au lieu de réécrire, ou corriger des deux côtés. |
| **Comprendre** | L'architecture de chaque projet en un schéma : quels écrans appellent quelles routes, quelles routes écrivent dans quelles tables. |
| **Améliorer** | Doublons, fonctions trop longues, méthodes sans doc, avec une consigne prête à donner à Claude. |
| **Styliser** | Un répertoire de styles et un atelier pour composer le tien, brique par brique. |
| **S'inspirer** | Les dépôts GitHub publics qui utilisent la même stack que ton projet. |

**Pour qui ?** Les développeurs qui ont plus d'une poignée de projets, les freelances qui
repartent souvent de zéro, les étudiants qui accumulent les TP, et tous ceux qui codent avec
Claude Code et veulent qu'il connaisse leur code.

Langages : Python, Java, Kotlin, Dart, JavaScript, TypeScript (et le JS dans le HTML).

---

## Le skill Claude Code

Le dossier [`skill/nox`](skill/nox/SKILL.md) est un
[skill Claude Code](https://code.claude.com/docs/en/skills). `install.sh` le relie dans
`~/.claude/skills/`, et Claude le charge tout seul dans **n'importe quel projet**.

### Avant / après

| Sans Nox | Avec Nox |
|---|---|
| Claude ne voit que le projet ouvert. | Claude connaît tous tes projets. |
| Il réécrit l'auth JWT une cinquième fois. | Il te dit « tu l'as déjà dans `mon-api/auth/jwt.py:42` » et propose de la reprendre. |
| Pour une modif qui traverse l'appli, il fouille fichier par fichier. | Il lit d'abord l'architecture : écran → route → service → table. |
| Le style de l'interface, c'est le rendu par défaut. | Il applique un style choisi avec toi, avec ses variables, sa typo et sa liste « À éviter ». |

### Ce qu'il fait, concrètement

| Moment | Ce que Claude fait |
|---|---|
| **Au début d'une session** | Lance `nox status`. Si le projet n'est pas dans le hub, il **te demande** s'il peut l'ajouter. Oui : le projet est découpé, indexé et relié aux autres. Non : il n'insiste pas. |
| **Avant d'écrire une fonction** | Cherche dans tous tes projets (`nox search`, `nox similar`). S'il trouve une méthode proche, il te la montre avec son fichier et sa ligne. |
| **Avant une modification sur plusieurs couches** | Lit l'architecture du projet (`nox archi`). |
| **Pour comprendre la structure** | Interroge le graphe avec graphify : chemin entre deux méthodes, même dans deux projets différents. |
| **Pendant un travail frontend** | Te propose un style du répertoire et l'applique. |
| **Quand tu demandes une passe d'amélioration** | Prend **une** ligne du rapport, crée une branche, fait le plus petit changement, lance les tests et ouvre une PR. Il ne fusionne jamais lui-même. |
| **Pour s'inspirer** | Cherche des dépôts publics de même stack et peut les indexer comme références. |

### À quoi ressemble une session

```text
Toi     : ajoute une route qui génère le PDF d'une facture

Claude  : nox search "générer un pdf de facture" -k 5
          → facturation-api · src/pdf/invoice.py:18 · InvoicePdf.render()   0.86

          Avant d'écrire, j'ai cherché dans ton hub : facturation-api a déjà
          InvoicePdf.render() (src/pdf/invoice.py:18), qui fait presque ça avec ReportLab.
          Je la reprends ici en l'adaptant à ton modèle Order ?
```

### Ses règles

- Il ne modifie jamais un projet ni le hub sans ton accord.
- Une connexion sémantique est une piste, pas une preuve : il vérifie le code avant d'affirmer
  que deux fonctions font la même chose.
- Il ne commite jamais ton index, tes rapports ni ta liste de projets.

Le détail du skill, et comment le personnaliser : [docs/skill.md](docs/skill.md).

---

## Captures

`nox serve` ouvre une interface unique sur `http://127.0.0.1:8765`. Ces captures viennent d'un
hub de démonstration construit avec trois dépôts publics :
[full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template),
[spring-petclinic](https://github.com/spring-projects/spring-petclinic) et
[node-express-realworld-example-app](https://github.com/gothinkster/node-express-realworld-example-app).

<p align="center">
  <img src="docs/screenshots/rapport-architecture.jpg" alt="Rapport d'architecture de spring-petclinic, OwnerController sélectionné">
  <br><sub><b>Rapport d'architecture.</b> Un clic sur un élément surligne tout son chemin, de l'écran jusqu'à la table.</sub>
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/recherche.jpg" alt="Recherche"><br><sub><b>Recherche.</b> En langage naturel, dans tous les projets. <kbd>/</kbd> pour chercher, <kbd>⌘ K</kbd> pour la palette.</sub></td>
    <td width="50%"><img src="docs/screenshots/rapport-base.jpg" alt="Tables et relations"><br><sub><b>Base de données.</b> Tables, colonnes, clés et relations, avec leur fichier et leur ligne.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/circuit.jpg" alt="Circuit d'un projet"><br><sub><b>Circuits.</b> Les méthodes d'un projet, reliées par leurs appels et leurs ressemblances.</sub></td>
    <td><img src="docs/screenshots/projets.jpg" alt="Projets"><br><sub><b>Projets.</b> Une fiche par projet : stack, taille, documentation, liens.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/ameliorations.jpg" alt="Améliorations"><br><sub><b>Améliorations.</b> Rien ne part tout seul : « Lancer » ouvre Claude Code avec la consigne.</sub></td>
    <td><img src="docs/screenshots/suivi.jpg" alt="Suivi"><br><sub><b>Suivi.</b> L'état du hub : index, connexions, pistes en attente.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/atelier-etapes.jpg" alt="Atelier, étapes"><br><sub><b>Atelier, étapes.</b> La partie à styliser, l'ambiance, puis un style de départ parmi 43.</sub></td>
    <td><img src="docs/screenshots/atelier-studio.jpg" alt="Atelier, studio"><br><sub><b>Atelier, studio.</b> L'aperçu au centre, les briques à droite, « Copier pour Claude » en bas.</sub></td>
  </tr>
</table>

---

## Installation

### Prérequis

- **Python 3.11 ou plus récent** (`python3 --version`)
- **git**
- macOS ou Linux (sous Windows, passe par WSL)
- Facultatif : [Claude Code](https://code.claude.com/docs), pour le skill et le bouton « Lancer »
- Facultatif : [Ollama](https://ollama.com) avec `nomic-embed-text`, pour de meilleures
  connexions entre projets

### Avec le script

```bash
git clone https://github.com/othmanealpro-crypto/Nox ~/nox
cd ~/nox && ./install.sh
```

<details>
<summary>Ce que fait <code>install.sh</code></summary>

1. trouve un Python 3.11+ ;
2. crée un environnement virtuel `.venv` et installe Nox, fastembed et
   [graphify](https://github.com/Graphify-Labs/graphify) ;
3. rend les commandes `nox` (et l'alias `nexus`) et `graphify` disponibles partout (`~/.local/bin`) ;
4. crée ta configuration `nox.toml` à partir de `nox.example.toml` ;
5. relie le skill dans `~/.claude/skills/nox` ;
6. ajoute `NOX_HOME` (et `~/.local/bin` au `PATH` si besoin) à ton `.zshrc` ou `.bashrc`.

Ouvre ensuite un nouveau terminal.
</details>

<details>
<summary>À la main</summary>

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e ".[fastembed]" graphifyy
cp nox.example.toml nox.toml
ln -s "$PWD/skill/nox" ~/.claude/skills/nox
export NOX_HOME="$PWD"
```

Sans fastembed ni Ollama, Nox marche quand même avec LSA (hors ligne, sans modèle à
télécharger), mais relie surtout des méthodes au vocabulaire proche.
</details>

### Mettre à jour

```bash
cd ~/nox && git pull && nox index
```

---

## Démarrage rapide

```bash
# 1. Ajoute tes projets (dossier local ou dépôt GitHub)
cd ~/code/mon-api   && nox add .
cd ~/code/mon-app   && nox add .
nox add mon-compte/un-autre-depot          # cloné dans workspace/

# 2. Construis les vues
nox graph --all       # graphe, circuits et tableau de bord
nox report            # pistes d'amélioration

# 3. Ouvre l'interface
nox serve             # http://127.0.0.1:8765
```

---

## Commandes

Toutes les commandes acceptent `--home <dossier>` pour viser un autre hub que `$NOX_HOME`.

<details open>
<summary><b>Gérer les projets</b></summary>

| Commande | Ce qu'elle fait |
|---|---|
| `nox status` | Le dossier courant est-il dans le hub ? (JSON, utilisé par le skill) |
| `nox add <dossier\|owner/repo>` | Ajoute un projet et l'indexe. Options : `--name`, `--tags`, `--local` (garde le chemin local), `--no-index` |
| `nox sync` | Clone ou met à jour les dépôts GitHub de `nox.toml` dans `workspace/` |
| `nox index` | Synchronise puis indexe tous les projets. Options : `--project <nom>`, `--no-sync` |
</details>

<details>
<summary><b>Chercher et relier</b></summary>

| Commande | Ce qu'elle fait |
|---|---|
| `nox search "<texte>"` | Recherche en langage naturel. Options : `-k 8`, `--project`, `--lang`, `--no-refs`, `--json` |
| `nox similar <méthode>` | Méthodes proches d'une méthode donnée. Options : `--other-projects`, `-k`, `--no-refs` |
| `nox show <méthode>` | Code, appels, appelants et connexions d'une méthode |
| `nox links` | Les connexions sémantiques les plus fortes. Options : `--cross` (entre projets seulement), `--project`, `-k` |
</details>

<details>
<summary><b>Comprendre et améliorer</b></summary>

| Commande | Ce qu'elle fait |
|---|---|
| `nox archi [projet]` | Architecture d'un projet en Markdown : écrans, routes, services, tables, liaisons. Sans argument : une ligne par projet |
| `nox report` | Rapport d'amélioration dans `reports/latest.md` |
| `nox stack` | Technologies détectées du projet courant |
| `nox explore` | Dépôts GitHub publics avec la même stack. Options : `--project`, `--keywords`, `--min-stars`, `-k`, `--add 3` (les ajoute comme références) |
</details>

<details>
<summary><b>Visualiser</b></summary>

| Commande | Ce qu'elle fait |
|---|---|
| `nox serve` | Ouvre l'interface avec la recherche neuronale. Options : `--port`, `--no-open`, `--refresh` (régénère d'abord les vues) |
| `nox graph --all` | Écrit `reports/graph.html`, un circuit par projet et le tableau de bord. Options : `--project`, `--refs`, `--out` |
| `nox dashboard` | Tableau de bord seul (`reports/index.html`) |
| `nox app` | Interface statique (`reports/app.html`), qui s'ouvre aussi sans serveur |
| `nox styles [slug] [-q mot]` | Répertoire de styles frontend, ou la fiche d'un style |
</details>

<details>
<summary><b>graphify</b></summary>

Le hub exporte `data/nexus-graph.json` au format graphify, enrichi des connexions sémantiques :

```bash
graphify path "login" "authenticate" --graph $NOX_HOME/data/nexus-graph.json
graphify explain "PdfService" --graph $NOX_HOME/data/nexus-graph.json
graphify query "où est gérée l'authentification ?" --graph $NOX_HOME/data/nexus-graph.json
```

Donne le nom seul de la méthode ou de la classe (`OwnerController`, `login`) : les identifiants
complets du graphe sont longs.
</details>

---

## Configuration

Tout se règle dans `nox.toml` (créé par `install.sh`, jamais suivi par git) :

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

Toutes les options : [docs/configuration.md](docs/configuration.md).

---

## Comment ça marche

```
        nox.toml (tes projets)            references.toml (dépôts d'inspiration)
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
 search       graph.html     report.md      nox serve      nexus-graph.json
 similar      circuits       (pistes)       (interface)      (graphify query)
```

1. **Extraction** : chaque fichier est découpé en méthodes et classes, avec leur code, leur
   signature et leur emplacement.
2. **Structure** : graphify (ou l'extracteur intégré) relie les méthodes par leurs appels réels.
3. **Embeddings** : chaque méthode devient un vecteur. Deux méthodes proches dans cet espace font
   probablement la même chose, même si elles ne se ressemblent pas mot pour mot.
4. **Architecture** : une analyse statique classe les fichiers en couches et suit les imports, les
   appels HTTP, les appels à la base et les clés étrangères. Un hub réel de 66 projets s'analyse
   en 4 secondes environ. Détails : [docs/architecture.md](docs/architecture.md).
5. **Vues** : graphe, circuits, rapport, interface, export graphify.

---

## Confidentialité

- **Tout reste local.** L'index (`data/`), les rapports (`reports/`), la liste de tes projets
  (`nox.toml`) et les clones (`workspace/`) sont ignorés par git.
- **Nox n'envoie aucun code en ligne.** Les embeddings sont calculés sur ta machine (Ollama,
  fastembed ou LSA). Quand le skill montre un résultat à Claude, cet extrait fait partie de ta
  session Claude, comme un fichier qu'il ouvre : n'ajoute pas au hub un projet que Claude ne doit
  pas voir. Seul `nox explore` interroge l'API publique de GitHub, avec des mots-clés
  de technologies.
- **Les secrets ne sont pas lus.** Les fichiers `.env*`, `*.pem`, `*.key` et autres clés sont
  ignorés par l'analyse d'architecture. Pour une base de données, seul son type est retenu.
- **Le serveur écoute sur `127.0.0.1`** uniquement et refuse les requêtes venues d'un autre nom
  d'hôte (protection contre le « DNS rebinding »).

Le détail : [docs/confidentialite.md](docs/confidentialite.md).

---

## FAQ

<details>
<summary><b>Ça marche sans Ollama ?</b></summary>

Oui. Nox prend Ollama s'il tourne, sinon fastembed (installé par `install.sh`, modèle
téléchargé une fois), sinon LSA, qui marche entièrement hors ligne. Ollama et fastembed relient
mieux deux méthodes écrites différemment.
</details>

<details>
<summary><b>Et mes dépôts privés ?</b></summary>

Ajoute-les en dossier local (`nox add . --local`) : ils sont lus en place, jamais copiés. En
`repo`, `nox sync` les clone avec tes identifiants git habituels.
</details>

<details>
<summary><b>Est-ce que mon code part quelque part ?</b></summary>

Non. Tout est calculé sur ta machine. Les seules connexions sortantes : `git clone`/`pull` de tes
dépôts, la recherche GitHub de `nox explore` (des mots-clés de technos), et le téléchargement
du modèle fastembed la première fois.
</details>

<details>
<summary><b>Ça consomme des tokens ?</b></summary>

Nox lui-même n'appelle aucun modèle de langage : graphify tourne sans LLM et les embeddings sont
locaux. Le skill fait lancer à Claude quelques commandes `nox` dont il lit les résultats, ce qui
coûte peu à côté d'une fonction réécrite de zéro.
</details>

<details>
<summary><b>Windows ?</b></summary>

Passe par WSL : Nox y fonctionne comme sous Linux. Il n'est pas testé directement sous Windows.
</details>

<details>
<summary><b>Je peux l'utiliser sans Claude Code ?</b></summary>

Oui. La CLI et l'interface marchent seules. Le skill ajoute le réflexe « chercher avant
d'écrire » à Claude, et le bouton « Lancer » des améliorations ouvre Claude Code ; sans lui,
« Copier la consigne » marche avec n'importe quel assistant.
</details>

<details>
<summary><b>Comment désinstaller ?</b></summary>

```bash
rm ~/.claude/skills/nox ~/.local/bin/nox ~/.local/bin/nexus ~/.local/bin/graphify
rm -rf ~/nox      # supprime aussi ton index et tes rapports
```

Retire ensuite la ligne `NOX_HOME` de ton `.zshrc` ou `.bashrc`.
</details>

Autres problèmes : [docs/depannage.md](docs/depannage.md).

---

## Limites connues

- L'analyse d'architecture est **statique** : elle lit le code sans l'exécuter. Une liaison
  marquée « déduit » est un rapprochement (même chemin d'URL), à vérifier dans le code.
- Les routes construites dynamiquement (URL entièrement calculées, routeurs générés) peuvent
  manquer.
- Avec LSA seul, les connexions entre projets reposent surtout sur le vocabulaire.
- Le bouton « Lancer » demande la commande `claude` et ouvre Terminal (macOS) ou le terminal par
  défaut (Linux).

---

## Idées pour la suite

Des pistes, pas des promesses. Les contributions sont bienvenues.

- D'autres langages : Go, Rust, PHP, C#.
- Export de l'architecture en diagramme Mermaid.
- Réindexation automatique d'un projet quand il change.
- Plus de frameworks pour l'analyse d'architecture (NestJS, Laravel, Rails).

---

## Documentation

| Page | Contenu |
|---|---|
| [Configuration](docs/configuration.md) | Toutes les options de `nox.toml` et de `references.toml` |
| [Le skill](docs/skill.md) | Déclencheurs, déroulé, personnalisation |
| [Architecture](docs/architecture.md) | Ce qui est détecté, par framework, et comment lire le schéma |
| [Styles](docs/styles.md) | Le répertoire, l'atelier et les briques |
| [Confidentialité](docs/confidentialite.md) | Ce qui est lu, stocké, envoyé |
| [Dépannage](docs/depannage.md) | Problèmes fréquents et solutions |

---

## Contribuer

- Un framework de plus pour l'analyse d'architecture, un langage pour l'extracteur, un style pour
  le répertoire : tout est bienvenu.
- Une PR = un sujet, avec un test. Jamais de code privé dans une fixture.
- Le guide complet : [CONTRIBUTING.md](CONTRIBUTING.md).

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
