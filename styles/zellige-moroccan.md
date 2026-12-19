---
name: Géométrie zellige (Maroc)
slug: zellige-moroccan
niche: niche
summary: Motifs géométriques à étoiles, émail profond, bilingue arabe-latin naturel.
keywords: maroc, arabe, motif, bilingue, géométrique
---

# Géométrie zellige (Maroc)

Motifs géométriques à étoiles, émail profond, bilingue arabe-latin naturel.

**Pour :** Projets ancrés au Maroc, culture, tourisme, marques locales, portfolio avec identité.

## Typographie

Latin : serif chaleureuse (Fraunces, Literata). Arabe : Readex Pro, IBM Plex Sans Arabic, Amiri pour les titres. Même hauteur optique entre les deux.

## Palette

```css
:root {
  --bg: #f6efe4;
  --ink: #1e2a2f;
  --emerald: #0f6e5c;
  --cobalt: #1d4e89;
  --ochre: #c9822b;
  --terracotta: #b5532e;
}
```

## Mise en page

Motif zellige en SVG en bordure ou en fond très discret (opacity .06), jamais derrière le texte. dir="rtl" propre pour l'arabe, logical properties (margin-inline).

## Mouvement

Motif qui se révèle par masque radial au chargement, 600ms, une fois.

## À faire

- Utiliser les logical properties CSS pour le bidirectionnel
- Motif comme cadre, pas comme papier peint

## À éviter

- Clichés touristiques (lanternes partout)
- Police arabe déformée ou en faux gras

## Références

- Médersa Ben Youssef (motifs)
- Arabic Type Design : 29LT
- Studio KO (Marrakech)

## Consigne pour Claude

> Applique le style « Géométrie zellige (Maroc) » : motifs géométriques à étoiles, émail profond, bilingue arabe-latin naturel. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
