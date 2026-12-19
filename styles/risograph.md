---
name: Risographie
slug: risograph
niche: niche
summary: Aplats de 2-3 encres qui se superposent, trame, léger décalage de repérage.
keywords: print, grain, affiche, couleurs
---

# Risographie

Aplats de 2-3 encres qui se superposent, trame, léger décalage de repérage.

**Pour :** Événements, affiches, portfolio créatif, landing de projet artistique.

## Typographie

Grotesque condensée (Bricolage Grotesque, Anton) + mono pour les détails.

## Palette

```css
:root {
  --bg: #f7f1e3;
  --ink-1: #ff48b0;
  --ink-2: #0078bf;
  --ink-3: #ffe800;
  --ink: #1f1a17;
}
```

## Mise en page

Formes superposées avec mix-blend-mode:multiply, images en bichromie, grain en SVG feTurbulence.

## Mouvement

Petit décalage aléatoire (1-2px) des calques au chargement, puis stable.

## À faire

- Limiter à 2-3 encres
- Utiliser multiply pour les superpositions
- Ajouter un grain léger

## À éviter

- Photos en couleurs réelles
- Ombres CSS

## Références

- Hato Press
- Colour Code Printing
- riso-color-chart (stencil.wiki)

## Consigne pour Claude

> Applique le style « Risographie » : aplats de 2-3 encres qui se superposent, trame, léger décalage de repérage. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
