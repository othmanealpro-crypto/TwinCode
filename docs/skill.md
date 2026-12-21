# Le skill Claude Code

[`skill/project-nexus/SKILL.md`](../skill/project-nexus/SKILL.md) est un
[skill Claude Code](https://code.claude.com/docs/en/skills) : un fichier d'instructions que Claude
charge quand la tâche s'y prête. Il apprend à Claude à se servir du hub Nexus dans **tous** tes
projets, pas seulement dans le dépôt Nexus.

## Installation

`install.sh` crée le lien :

```bash
~/.claude/skills/project-nexus -> ~/project-nexus/skill/project-nexus
```

Comme c'est un lien, un `git pull` du hub met le skill à jour. Pour l'installer à la main :

```bash
mkdir -p ~/.claude/skills
ln -s "$NEXUS_HOME/skill/project-nexus" ~/.claude/skills/project-nexus
```

Le skill a besoin de la commande `nexus` dans le `PATH` et de `NEXUS_HOME` (ou d'un hub dans
`~/project-nexus`). Si le hub est introuvable, Claude te le dit et te propose la commande
d'installation.

## Quand Claude l'utilise

La description du skill couvre tout travail de code : vérifier qu'une fonction n'existe pas
déjà ailleurs, ajouter le projet au hub, explorer des dépôts de même stack, choisir un style,
expliquer l'architecture, ou lancer une passe d'amélioration. Tu peux aussi le demander
directement : « regarde dans mon hub si… ».

## Le déroulé

### 1. Au début d'un travail

```text
Claude ─ nexus status ─▶ {"in_hub": false, "suggested_name": "mon-app", ...}
Claude : « Ce projet (mon-app) n'est pas encore dans ton hub Nexus. Je l'ajoute pour le
          segmenter en méthodes et le relier à tes autres projets ? »
Toi    : oui
Claude ─ nexus add . --tags flutter,supabase
```

Claude **demande toujours** avant d'ajouter. Si tu refuses, il ne redemande pas pendant la
session. Si le projet est déjà dans le hub mais a beaucoup changé, il propose
`nexus index --project <nom>`.

### 2. Avant d'écrire une fonction

```bash
nexus search "envoyer un email de confirmation" -k 8
nexus similar sendConfirmation --other-projects
nexus show MailService.send
```

S'il trouve une méthode proche, Claude te la montre avec son projet et son `fichier:ligne`, et
propose de la réutiliser, de l'adapter, ou de l'améliorer des deux côtés.

### 3. Comprendre la structure

```bash
graphify path "A::login" "B::authenticate" --graph $NEXUS_HOME/data/nexus-graph.json
graphify explain "A::PdfService" --graph $NEXUS_HOME/data/nexus-graph.json
```

Les liens `semantically_similar_to` (INFERRED) viennent de Nexus, les autres de graphify
(EXTRACTED).

### 4. Expliquer l'architecture

`nexus archi <projet>` avant une modification qui traverse plusieurs couches (un champ ajouté de
l'écran jusqu'à la table, par exemple). Une liaison « déduit » est vérifiée dans le code avant
d'être affirmée. Voir [architecture.md](architecture.md).

### 5. Travail frontend

`nexus styles`, choix d'un style avec toi, lecture de sa fiche, application de ses variables CSS,
de sa typographie et de sa liste « À éviter ». Voir [styles.md](styles.md).

### 6. Passe d'amélioration (seulement quand tu la demandes)

1. `nexus report` écrit `reports/latest.md`.
2. Claude prend **une** ligne du rapport.
3. Il crée une branche `nexus/<sujet>` dans le projet concerné.
4. Il fait le plus petit changement qui règle le problème et lance les tests du projet.
5. Il ouvre une PR qui cite la ligne du rapport. **Il ne fusionne jamais.**
6. Après ta fusion : `nexus index --project <nom>`.

### 7. S'inspirer de GitHub

```bash
nexus stack                                  # technos du projet courant
nexus explore --project mon-app              # dépôts publics de même stack
nexus explore --project mon-app --add 3      # les 3 meilleurs deviennent des références
nexus index
```

Claude vérifie la licence avant de reprendre du code et préfère s'inspirer de l'approche.

## Les règles du skill

- Ne jamais modifier un projet ni le hub sans ton accord sur ce qui va changer.
- Une connexion sémantique est une piste : vérifier le code avant d'affirmer que deux fonctions
  font la même chose.
- Ne jamais commiter ni pousser `nexus.toml`, `data/`, `reports/` ou `workspace/`.

## Personnaliser

Le skill est un simple fichier Markdown. Pour changer son comportement (ne jamais proposer
d'ajouter un projet, toujours lancer `nexus archi` d'abord, etc.), modifie
`skill/project-nexus/SKILL.md`. Garde l'en-tête `name` / `description` : c'est la description
qui décide quand Claude charge le skill.
