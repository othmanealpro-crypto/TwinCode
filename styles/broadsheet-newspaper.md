---
name: Journal grand format
slug: broadsheet-newspaper
niche: niche
summary: Colonnes serrées, filets, manchettes, densité d'information assumée.
keywords: journal, colonnes, densité, news
---

# Journal grand format

Colonnes serrées, filets, manchettes, densité d'information assumée.

**Pour :** Agrégateurs, newsletters, changelogs, pages de rapport (rapport TwinCode !).

## Typographie

Serif condensée de titrage (Playfair Display SC, Chomsky) + serif de texte 16px justifiée avec hyphens:auto.

## Palette

```css
:root {
  --bg: #f2efe8;
  --ink: #151515;
  --rule: #151515;
  --accent: #8b0000;
}
```

## Mise en page

CSS columns, filets de 1px entre colonnes, date et numéro d'édition en tête.

## Mouvement

Aucune.

## À faire

- Hyphénation et justification soignées
- Filets plutôt que cartes

## À éviter

- Couleurs vives
- Grandes marges vides

## Références

- The New York Times 1900 (archives)
- newspaper.css
- hn.premii.com

## Consigne pour Claude

> Applique le style « Journal grand format » : colonnes serrées, filets, manchettes, densité d'information assumée. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
