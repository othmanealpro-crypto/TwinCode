# Styles : le répertoire et l'atelier

TwinCode aide à donner une vraie personnalité à une interface, au lieu du rendu générique qu'on
obtient par défaut. Trois outils, du plus simple au plus complet.

## 1. Le répertoire de fiches (`styles/*.md`)

Une vingtaine de styles connus et de niche : néo-brutalisme, Swiss international, éditorial
magazine, wabi-sabi, Dieter Rams, terminal, risographie, zellige marocain, solarpunk… Chaque fiche
donne les polices, la palette en variables CSS, la mise en page, le mouvement, ce qu'il faut faire
et éviter, et des références.

```bash
twincode styles                   # liste
twincode styles -q dashboard      # filtre par mot-clé
twincode styles neo-brutalism     # fiche complète
```

Dans Claude Code : « applique le style `editorial-magazine` du hub à cette page ». Le skill lit la
fiche et applique ses variables, sa typographie et sa liste « À éviter ».

[`styles/README.md`](../styles/README.md) contient aussi huit règles pour « humaniser » une
interface, quel que soit le style.

## 2. Les boutons (`styles/boutons.md`)

27 boutons décrits avec leur code : types (primaire, fantôme, destructif, scindé…), formes
(pilule, néo-brutal, coin coupé, tampon…) et animations (pression, remplissage, chargement,
succès, erreur…). `twincode styles boutons` les affiche.

## 3. L'atelier (onglet Styles de `twincode serve`)

L'atelier compose un style **brique par brique**, avec un aperçu vivant.

### Les trois étapes

1. **La partie** à styliser : dashboard, barre latérale, cartes, boutons, formulaires, textes ou
   page d'accueil.
2. **L'ambiance** : une famille (minimal et SaaS, dashboard pro, éditorial, rétro, brutal, tech,
   ludique, nature, culture et voyage, luxe et sombre) et un ton clair ou sombre.
3. **Le style de départ** parmi 43 combinaisons prêtes, ou « Partir de zéro ».

![Étapes de l'atelier](screenshots/atelier-etapes.jpg)

### Le studio

- **Au centre**, l'aperçu de la partie choisie, avec de vraies données. Clique sur une zone de
  l'aperçu pour aller droit à ses réglages. Les boutons Ordinateur, Tablette et Mobile changent
  sa largeur.
- **À droite**, le panneau **Réglages** : un menu « Partir d'un style complet » puis les
  catégories de briques. Une brique par catégorie, sauf les effets qui se cumulent :

| Catégorie | Ce qu'elle règle |
|---|---|
| Palette | Couleurs de fond, de texte, d'accent et des séries de graphiques |
| Typographie | Polices du texte, des titres et des chiffres |
| Mise en page | Barre latérale, menu en haut, grille bento… |
| Forme | Rayon des coins |
| Densité | Espace entre et dans les éléments |
| Cartes | Bordure, ombre, verre, brutal… |
| Boutons | Style des boutons principaux et secondaires |
| Graphiques | Forme de visualisation par défaut |
| Tableaux | Affichage des lignes de données |
| Navigation | Onglets et menu de sections |
| Mouvement | Durées, courbes, entrée des éléments |
| Effets | Touches d'ambiance : grain, grille de fond, aurore, lignes CRT, lueur |

- Les onglets au-dessus de l'aperçu passent d'une partie à l'autre sans perdre le style.
- Le bouton Réglages masque ou affiche le panneau. Sous 1150 px de large, il devient un tiroir.

![Studio de l'atelier](screenshots/atelier-studio.jpg)

### Copier pour Claude

En bas du panneau, **Copier pour Claude** produit une consigne complète : la portée (quelle partie du
projet changer), les variables CSS, les polices, les règles de chaque brique et la liste « À
éviter ». Colle-la dans Claude Code, dans le projet que tu veux styliser.

## D'où viennent les briques

[`styles/bricks.json`](../styles/bricks.json) contient 98 briques et 43 combinaisons. Une partie
est faite maison, les autres reprennent des valeurs publiées par des projets libres : Primer,
Tabler, Tremor, Carbon, Open Props, Radix Colors, Catppuccin, Rosé Pine, Nord, Dracula, Tokyo
Night, Solarized, 98.css, NES.css, neobrutalism-components, shadcn/ui, daisyUI, AdminLTE, et les
polices Inter, IBM Plex et Geist. Chaque brique cite son dépôt et sa licence (MIT, Apache-2.0,
OFL-1.1).

## Ajouter un style ou une brique

- **Une fiche** : copie une fiche de `styles/`, garde l'en-tête (`name`, `slug`, `niche`,
  `summary`, `keywords`) et les sections.
- **Une brique** : ajoute une entrée à `bricks` dans `styles/bricks.json` avec `id`, `cat`,
  `name`, `desc`, `vars` (variables CSS), `rule` (la consigne) et `src` (`repo`, `license`).
  Cite toujours la source et la licence.
