# Répertoire de styles frontend

Des styles connus et de niche, chacun avec ses polices, sa palette en variables CSS,
sa mise en page, son mouvement, ce qu'il faut faire et éviter, et des références.
Ils complètent tes skills UX (anti-slop, typography, spacing, colour-palette, motion...).

Utilisation :

```bash
twincode styles                 # liste
twincode styles -q dashboard    # filtre par mot-clé
twincode styles zellige-moroccan  # fiche complète
```

Dans Claude Code : « applique le style `editorial-magazine` du hub à cette page ».

## Boutons

La galerie [boutons.md](boutons.md) décrit 27 boutons : types (primaire, fantôme, destructif, scindé…), formes (pilule, néo-brutal, coin coupé, tampon…) et animations (pression, remplissage, chargement, succès, erreur…). Aperçu vivant dans l'onglet Styles de `twincode serve`.

## Humaniser une interface, quel que soit le style

1. **Du vrai contenu d'abord.** Pas de lorem ipsum, pas de « Unlock your potential ». Des phrases que tu dirais à voix haute.
2. **Un parti pris, pas dix.** Choisis un style et une couleur d'accent. Le reste est neutre.
3. **Asymétrie volontaire.** Une grille, puis un élément qui la casse exprès.
4. **Une trace humaine.** Un soulignement dessiné, une photo à toi, une note manuscrite, un détail local.
5. **Typographie avant décoration.** Deux polices maximum, une échelle claire, des longueurs de ligne de 60-75 caractères.
6. **Mouvement rare et utile.** Il explique un changement, il ne décore pas. Toujours `prefers-reduced-motion`.
7. **Pas de « slop » IA.** Pas de glassmorphism par défaut, pas de dégradés violet-bleu, pas d'icônes 3D génériques, pas d'emojis dans les titres.
8. **États réels.** Vide, chargement, erreur, succès : chacun écrit comme une personne.

## Les styles

| Style | Niveau | Pour |
|---|---|---|
| [Style suisse (International Typographic Style)](swiss-international.md) | connu | Portfolios, sites d'agence, documentation, CV. |
| [Néo-brutalisme](neo-brutalism.md) | connu | Side projects, landing pages de produit indé, outils pour développeurs. |
| [Éditorial magazine](editorial-magazine.md) | connu | Blogs, études de cas, pages de projet, portfolio d'écriture. |
| [Grille bento](bento-grid.md) | connu | Pages d'accueil de portfolio, présentation de fonctionnalités, tableaux de bord perso. |
| [Minimalisme japonais (Ma)](japanese-ma.md) | connu | Portfolios photo, marques artisanales, pages « à propos ». |
| [Esthétique terminal](terminal-cli.md) | connu | Portfolios de dev, docs d'outils, pages de statut. |
| [Risographie](risograph.md) | niche | Événements, affiches, portfolio créatif, landing de projet artistique. |
| [Fonctionnalisme Braun / Dieter Rams](dieter-rams.md) | niche | Outils, réglages, calculatrices, petites apps utilitaires. |
| [Solarpunk](solarpunk.md) | niche | Projets agri/climat, associations, coopératives. |
| [Géométrie zellige (Maroc)](zellige-moroccan.md) | niche | Projets ancrés au Maroc, culture, tourisme, marques locales, portfolio avec identité. |
| [Journal grand format](broadsheet-newspaper.md) | niche | Agrégateurs, newsletters, changelogs, pages de rapport (rapport TwinCode !). |
| [Plan technique (blueprint)](blueprint-technical.md) | niche | Docs d'architecture, présentations de systèmes, portfolio d'ingénieur (microservices !). |
| [Zine photocopié](zine-photocopy.md) | niche | Pages perso, projets étudiants, collectifs, pages « à propos ». |
| [SaaS calme (à la Linear)](quiet-saas.md) | connu | Dashboards, outils internes (dashboard médical !), apps de productivité. |
| [Anti-design / web brut](anti-design.md) | niche | Pages perso d'artistes, manifestes, expériences. |
| [Memphis](memphis.md) | niche | Événements, produits pour enfants ou créatifs, pages de campagne. |
| [Wabi-sabi numérique](wabi-sabi.md) | niche | Artisans, céramique, cafés, portfolios de designers produit. |
| [Index d'archive / bibliothèque](archival-index.md) | niche | Portfolios avec beaucoup de projets, bases de connaissances, ce hub TwinCode. |

## Atelier (briques et répertoire)

Onglet Styles > Atelier : 68 briques en 12 catégories (palette, typo, mise en page, forme, densité, cartes, boutons, graphiques, tableaux, navigation, mouvement, effets), reprises de dépôts GitHub sous licence libre (Nord, Dracula, Catppuccin, Rosé Pine, Tokyo Night, Solarized, Radix Colors, Primer, Carbon, Tabler, Open Props, shadcn/ui, Tremor, daisyUI, neobrutalism-components, 98.css, NES.css…), chaque source citée. Glisse les briques dans ton combo, regarde l'aperçu, puis « Copier pour Claude ». Catalogue : `styles/bricks.json`, régénéré par `python tools/make_bricks.py`.

Le **Répertoire** de l'atelier propose 43 styles complets en 10 familles (les 18 fiches ci-dessus, les combos d'origine et des styles tirés de palettes libres : Nord, Dracula, Catppuccin, Rosé Pine, Solarized, Primer, Tabler, Carbon…). Chaque style a une miniature, un badge de contraste, « Utiliser ce style » et « Copier pour Claude ».
