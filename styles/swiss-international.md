---
name: Style suisse (International Typographic Style)
slug: swiss-international
niche: connu
summary: Grille stricte, grotesque, asymétrie maîtrisée, le texte comme image.
keywords: grille, helvetica, minimal, typographie
---

# Style suisse (International Typographic Style)

Grille stricte, grotesque, asymétrie maîtrisée, le texte comme image.

**Pour :** Portfolios, sites d'agence, documentation, CV.

## Typographie

Une grotesque (Inter Tight, Neue Haas Grotesk, Helvetica Now, Söhne). Titres énormes serrés (letter-spacing -0.03em), texte courant 16-17px, 2 graisses maximum.

## Palette

```css
:root {
  --bg: #f4f2ee;
  --ink: #111111;
  --accent: #e30613;
  --line: #111111;
}
```

## Mise en page

Grille 12 colonnes visible ou implicite, alignement en drapeau à gauche, beaucoup de vide, numéros de section en gros.

## Mouvement

Presque aucune animation. Transitions de 120ms en opacité.

## À faire

- Aligner TOUT sur la grille, y compris les images
- Une seule couleur d'accent, utilisée rarement
- Hiérarchie par la taille et la position, pas par la couleur

## À éviter

- Ombres portées
- Coins arrondis
- Dégradés
- Icônes décoratives

## Références

- Josef Müller-Brockmann, Grid Systems in Graphic Design
- Experimental Jetset
- swissted.com

## Consigne pour Claude

> Applique le style « Style suisse (International Typographic Style) » : grille stricte, grotesque, asymétrie maîtrisée, le texte comme image. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
