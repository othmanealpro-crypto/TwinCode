---
name: Anti-design / web brut
slug: anti-design
niche: niche
summary: Règles cassées volontairement : HTML presque nu, liens bleus, contrastes bruts.
keywords: brut, html, expérimental, artiste
---

# Anti-design / web brut

Règles cassées volontairement : HTML presque nu, liens bleus, contrastes bruts.

**Pour :** Pages perso d'artistes, manifestes, expériences.

## Typographie

Times New Roman ou la police système, tailles par défaut, liens soulignés bleus.

## Palette

```css
:root {
  --bg: #ffffff;
  --ink: #000000;
  --link: #0000ee;
  --visited: #551a8b;
}
```

## Mise en page

Flux HTML par défaut, tableaux, <hr>, images en taille réelle.

## Mouvement

Aucune.

## À faire

- Rester accessible : la structure HTML fait tout le travail
- Un geste fort par page

## À éviter

- L'utiliser pour un produit commercial sans raison

## Références

- brutalistwebsites.com
- Bloomberg Businessweek (couvertures)

## Consigne pour Claude

> Applique le style « Anti-design / web brut » : règles cassées volontairement : HTML presque nu, liens bleus, contrastes bruts. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
