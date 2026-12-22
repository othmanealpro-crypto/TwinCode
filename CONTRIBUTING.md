# Contribuer

Merci de ton intérêt. TwinCode est petit et sans dépendance lourde : numpy et scikit-learn
seulement, le reste est facultatif. Garde-le comme ça.

## Mettre en place

```bash
git clone https://github.com/othmanealpro-crypto/TwinCode
cd TwinCode
python3.12 -m venv .venv
.venv/bin/pip install -e . pytest
.venv/bin/python -m pytest -q
```

Pour essayer l'interface sur un hub de test sans toucher au tien :

```bash
mkdir -p /tmp/demo && cp twincode.example.toml /tmp/demo/twincode.toml
# ajoute 2 ou 3 dépôts publics dans /tmp/demo/twincode.toml, puis :
twincode --home /tmp/demo index
twincode --home /tmp/demo serve
```

## Où est quoi

| Fichier | Rôle |
|---|---|
| `twincode/cli.py` | Les commandes |
| `twincode/config.py` | Lecture de `twincode.toml` et `references.toml` |
| `twincode/extract.py` | Découpage en méthodes et classes |
| `twincode/graphify_bridge.py` | Pont vers graphify |
| `twincode/embed.py` | Embeddings : Ollama, fastembed, LSA |
| `twincode/index.py` | Construction de l'index et des liens |
| `twincode/architecture.py` | Analyse d'architecture (une fonction `_scan_<langage>` par langage) |
| `twincode/report.py` | Rapport d'amélioration |
| `twincode/viz.py`, `twincode/dashboard.py` | Graphe, circuits, tableau de bord |
| `twincode/app.py`, `twincode/assets/` | Interface unique et serveur local |
| `styles/` | Fiches de styles, briques et boutons de l'atelier |
| `skill/twincode/SKILL.md` | Le skill Claude Code |

## Proposer un changement

1. Ouvre d'abord une issue pour un gros changement.
2. Une PR = un sujet. Le plus petit changement qui règle le problème.
3. Ajoute un test. Pour l'analyse d'architecture, une petite fixture dans
   `tests/fixtures/archi/<cas>/` (quelques fichiers suffisent) et un test dans
   `tests/test_architecture.py` qui vérifie les routes, tables et liaisons attendues.
4. `pytest -q` doit passer. La CI le lance sur Python 3.11, 3.12 et 3.13.
   Si tu touches à la recherche, compare `python tools/eval.py` avant et après.

## Règles

- **Jamais de code privé** dans une issue, une PR ou une fixture : réduis le cas à quelques
  lignes inventées.
- **Ne commite jamais** `twincode.toml`, `references.toml`, `data/`, `reports/` ni `workspace/`.
  Ils sont dans le `.gitignore` : si `git status` les montre, quelque chose ne va pas.
- **Les secrets** : l'analyse ne doit jamais lire un `.env` ni recopier une URL de connexion.
  Un test le vérifie, garde-le vert.
- **Les briques de style** citent leur dépôt source et leur licence.
- L'interface est en français. Les textes visibles s'écrivent comme on parle, sans jargon.
