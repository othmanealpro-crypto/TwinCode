---
name: Néo-brutalisme
slug: neo-brutalism
niche: connu
summary: Bordures noires épaisses, ombres dures décalées, couleurs franches, assumé et ludique.
keywords: brutal, gras, bordures, indé
---

# Néo-brutalisme

Bordures noires épaisses, ombres dures décalées, couleurs franches, assumé et ludique.

**Pour :** Side projects, landing pages de produit indé, outils pour développeurs.

## Typographie

Grotesque large ou mono (Space Grotesk, Archivo Black, JetBrains Mono). Titres en gras 800.

## Palette

```css
:root {
  --bg: #fffbe8;
  --ink: #000000;
  --accent: #ff5c00;
  --accent-2: #7df9ff;
  --shadow: 4px 4px 0 #000;
}
```

## Mise en page

Cartes avec border:3px solid #000 et box-shadow dure sans flou. Blocs empilés, peu d'alignements subtils.

## Mouvement

Au survol, le bloc se déplace de 2px vers l'ombre (transform). 80-120ms, pas d'easing élastique.

## À faire

- Garder une palette de 3 couleurs vives max
- Contraste AA même sur les couleurs vives
- Boutons lisibles comme des boutons

## À éviter

- Mélanger avec du glassmorphism
- Ombres floues
- Gris subtils

## Références

- gumroad.com (refonte 2021)
- neobrutalism.dev
- figma.com/community : Neubrutalism UI

## Consigne pour Claude

> Applique le style « Néo-brutalisme » : bordures noires épaisses, ombres dures décalées, couleurs franches, assumé et ludique. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
