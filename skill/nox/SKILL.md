---
name: nox
description: Hub de connaissance local qui relie tous les projets de l'utilisateur. Use in ANY coding project to check whether code already exists elsewhere before writing it, to find connections between methods across projects, to add the current project to the hub, to explore GitHub repos with the same stack, to pick a frontend style, to explain a project's architecture (interface, API, services, database), or to run a continuous-improvement pass.
---

# Nox

Le hub vit dans un clone local du dépôt Nox (dossier `~/nox` par défaut). Son index (`data/`), ses rapports
(`reports/`) et sa liste de projets (`nox.toml`) restent sur la machine : ils sont ignorés par git
et ne doivent jamais être commités ni poussés. Son dossier est `$NOX_HOME`
(`$NEXUS_HOME` sur une ancienne installation), sinon `~/nox`. Toutes les commandes passent par
la CLI `nox` ; si elle est introuvable, `nexus` est le même programme sous son ancien nom
(ou `python -m nexus` depuis ce dossier). Si le hub est introuvable, dis-le à l'utilisateur et propose :
`git clone https://github.com/othmanealpro-crypto/Nox ~/nox && cd ~/nox && ./install.sh`.

## 1. Au début d'un travail dans un projet

1. Lance `nox status` depuis le dossier du projet. Il répond en JSON avec `in_hub`.
2. Si `in_hub` est `false`, **demande confirmation** à l'utilisateur avant toute chose :
   « Ce projet (`<suggested_name>`) n'est pas encore dans ton hub Nox. Je l'ajoute pour le
   segmenter en méthodes et le relier à tes autres projets ? »
   - Oui : `nox add . --tags <technos>` (segmente et indexe). Rien n'est envoyé en ligne.
     Si le projet n'a pas de remote GitHub, `nox add . --local` garde le chemin local.
   - Non : continue sans, et ne redemande pas pendant cette session.
3. Si `in_hub` est `true` mais l'index date (le projet a changé), propose `nox index --project <nom>`.

## 2. Avant d'écrire une fonction

- `nox search "<ce que la fonction doit faire>" -k 8` : cherche dans tous les projets.
- `nox similar <nom_de_méthode> --other-projects` : jumeaux d'une méthode existante ailleurs.
- `nox show <nom>` : code, appels, appelants, connexions sémantiques.
- Si une méthode proche existe, montre-la à l'utilisateur et propose de la réutiliser,
  de l'adapter, ou de l'améliorer des deux côtés. Cite toujours le projet et le fichier:ligne.

## 3. Comprendre la structure (graphify)

Le hub exporte un graphe au format graphify, enrichi des connexions sémantiques :
- `graphify explain "<NomDeMéthodeOuClasse>" --graph $NOX_HOME/data/nexus-graph.json`
- `graphify path "A" "B" --graph $NOX_HOME/data/nexus-graph.json` : chemin entre deux méthodes, même dans deux projets différents.
- `graphify query "<question>" --graph $NOX_HOME/data/nexus-graph.json`
Donne le nom seul (`OwnerController`, `login`), pas `Projet::id` : les ids complets sont longs.
Les liens `semantically_similar_to` (INFERRED) viennent de Nox ; les autres de graphify (EXTRACTED).

## 4. Expliquer l'architecture d'un projet

`nox archi <projet>` écrit en Markdown l'architecture du projet : écrans et composants, routes
de l'API, services, entités, tables (colonnes, relations) et les liaisons entre eux (imports, appels
HTTP, lectures et écritures en base), chacun avec son fichier:ligne. Lis-le avant une modification
qui traverse plusieurs couches. Une liaison « déduit » est un rapprochement (même chemin d'URL) :
vérifie-la dans le code. L'onglet Rapport de `nox serve` montre le même contenu en schéma.

## 5. Visualiser

`nox graph --all` écrit `reports/graph.html` (vues « Entre projets », « Connexions
inter-projets », « Circuit d'un projet ») et une page par projet dans `reports/circuits/`.
Il écrit aussi `reports/index.html`, le tableau de bord de tous les projets (fiches, stats,
technos, matrice « qui ressemble à qui »). Ouvre-les dans le navigateur (`open` sur macOS).

## 6. Amélioration continue

1. `nox report` écrit `reports/latest.md` : projets miroirs, méthodes jumelles entre projets,
   doublons internes, fonctions trop longues, points chauds sans doc, inspirations externes.
2. Quand l'utilisateur demande une passe d'amélioration : prends **une** ligne du rapport,
   crée une branche `nexus/<sujet>` dans le projet concerné, fais le changement le plus petit
   qui règle le problème, lance les tests du projet, puis ouvre une PR qui cite la ligne du rapport.
   Ne fusionne jamais toi-même.
3. Après fusion, `nox index --project <nom>` pour mettre le hub à jour.

## 7. S'inspirer de dépôts GitHub avec les mêmes technologies

- `nox stack` : technologies détectées du projet courant.
- `nox explore --project <nom>` : dépôts publics populaires avec la même stack.
- `nox explore --project <nom> --add 3` puis `nox index` : les 3 meilleurs deviennent des
  références indexées. `nox similar <méthode>` montre alors comment d'autres l'ont écrite.
  Vérifie la licence avant de reprendre du code ; préfère s'inspirer de l'approche.

## 8. Travail frontend

Avant de styliser une interface : `nox styles` (ou `nox styles -q <mot>`), choisis un style
avec l'utilisateur, lis sa fiche (`nox styles <slug>`) et applique ses variables CSS, sa
typographie et sa liste « À éviter ». Lis aussi `styles/README.md` (« Humaniser une interface »).
Pour les boutons (types, formes, animations), lis `styles/boutons.md` (`nox styles boutons`) et
reprends la classe `b-<slug>` qui va avec le style choisi. Ces fiches complètent les skills UX installés (anti-slop, typography, spacing, motion...).

## Règles

- Ne modifie jamais un projet ni le hub sans l'accord de l'utilisateur sur ce qui va changer.
- Les connexions sémantiques sont des pistes, pas des certitudes : vérifie le code avant d'affirmer qu'il fait la même chose.
- Si l'index est absent : `nox index`.
- Ne commite et ne pousse jamais `nox.toml`, `data/`, `reports/` ni `workspace/` : ils contiennent le code des projets de l'utilisateur.
