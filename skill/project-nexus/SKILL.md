---
name: project-nexus
description: Hub de connaissance de tous les projets d'Othmane. Use in ANY coding project to check whether code already exists elsewhere before writing it, to find connections between methods across projects, to add the current project to the hub, to explore GitHub repos with the same stack, to pick a frontend style, or to run a continuous-improvement pass.
---

# Project Nexus

Le hub vit dans un dépôt `project-nexus` cloné localement. Son dossier est `$NEXUS_HOME`,
sinon `~/project-nexus`. Toutes les commandes passent par la CLI `nexus` (ou `python -m nexus`
depuis ce dossier). Si le hub est introuvable, dis-le à l'utilisateur et propose :
`git clone https://github.com/othmanealpro-crypto/project-nexus ~/project-nexus && cd ~/project-nexus && ./install.sh`.

## 1. Au début d'un travail dans un projet

1. Lance `nexus status` depuis le dossier du projet. Il répond en JSON avec `in_hub`.
2. Si `in_hub` est `false`, **demande confirmation** à l'utilisateur avant toute chose :
   « Ce projet (`<suggested_name>`) n'est pas encore dans ton hub Nexus. Je l'ajoute pour le
   segmenter en méthodes et le relier à tes autres projets ? »
   - Oui : `nexus add . --tags <technos>` (clone, segmente, indexe), puis
     `git -C $NEXUS_HOME add nexus.toml data reports && git -C $NEXUS_HOME commit -m "Ajoute <nom> au hub" && git -C $NEXUS_HOME push`.
     Si le projet n'a pas de remote GitHub, `nexus add . --local` garde le chemin local (non poussé).
   - Non : continue sans, et ne redemande pas pendant cette session.
3. Si `in_hub` est `true` mais l'index date (le projet a changé), propose `nexus index --project <nom>`.

## 2. Avant d'écrire une fonction

- `nexus search "<ce que la fonction doit faire>" -k 8` : cherche dans tous les projets.
- `nexus similar <nom_de_méthode> --other-projects` : jumeaux d'une méthode existante ailleurs.
- `nexus show <nom>` : code, appels, appelants, connexions sémantiques.
- Si une méthode proche existe, montre-la à l'utilisateur et propose de la réutiliser,
  de l'adapter, ou de l'améliorer des deux côtés. Cite toujours le projet et le fichier:ligne.

## 3. Comprendre la structure (graphify)

Le hub exporte un graphe au format graphify, enrichi des connexions sémantiques :
- `graphify explain "<Projet>::<id>" --graph $NEXUS_HOME/data/nexus-graph.json`
- `graphify path "A" "B" --graph $NEXUS_HOME/data/nexus-graph.json` : chemin entre deux méthodes, même dans deux projets différents.
- `graphify query "<question>" --graph $NEXUS_HOME/data/nexus-graph.json`
Les liens `semantically_similar_to` (INFERRED) viennent de Nexus ; les autres de graphify (EXTRACTED).

## 4. Visualiser

`nexus graph --all` écrit `reports/graph.html` (vues « Entre projets », « Connexions
inter-projets », « Circuit d'un projet ») et une page par projet dans `reports/circuits/`.
Il écrit aussi `reports/index.html`, le tableau de bord de tous les projets (fiches, stats,
technos, matrice « qui ressemble à qui »). Ouvre-les dans le navigateur (`open` sur macOS).

## 5. Amélioration continue

1. `nexus report` écrit `reports/latest.md` : projets miroirs, méthodes jumelles entre projets,
   doublons internes, fonctions trop longues, points chauds sans doc, inspirations externes.
2. Quand l'utilisateur demande une passe d'amélioration : prends **une** ligne du rapport,
   crée une branche `nexus/<sujet>` dans le projet concerné, fais le changement le plus petit
   qui règle le problème, lance les tests du projet, puis ouvre une PR qui cite la ligne du rapport.
   Ne fusionne jamais toi-même.
3. Après fusion, `nexus index --project <nom>` pour mettre le hub à jour.

## 6. S'inspirer de dépôts GitHub avec les mêmes technologies

- `nexus stack` : technologies détectées du projet courant.
- `nexus explore --project <nom>` : dépôts publics populaires avec la même stack.
- `nexus explore --project <nom> --add 3` puis `nexus index` : les 3 meilleurs deviennent des
  références indexées. `nexus similar <méthode>` montre alors comment d'autres l'ont écrite.
  Vérifie la licence avant de reprendre du code ; préfère s'inspirer de l'approche.

## 7. Travail frontend

Avant de styliser une interface : `nexus styles` (ou `nexus styles -q <mot>`), choisis un style
avec l'utilisateur, lis sa fiche (`nexus styles <slug>`) et applique ses variables CSS, sa
typographie et sa liste « À éviter ». Lis aussi `styles/README.md` (« Humaniser une interface »).
Pour les boutons (types, formes, animations), lis `styles/boutons.md` (`nexus styles boutons`) et
reprends la classe `b-<slug>` qui va avec le style choisi. Ces fiches complètent les skills UX installés (anti-slop, typography, spacing, motion...).

## Règles

- Ne modifie jamais un projet ni le hub sans l'accord de l'utilisateur sur ce qui va changer.
- Les connexions sémantiques sont des pistes, pas des certitudes : vérifie le code avant d'affirmer qu'il fait la même chose.
- Si l'index est absent : `nexus index`.
