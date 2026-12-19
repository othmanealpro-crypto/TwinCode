---
name: Zine photocopié
slug: zine-photocopy
niche: niche
summary: Collage, scotch, texte tapé, photocopie contrastée : fait main et sincère.
keywords: fait main, collage, perso, sincère
---

# Zine photocopié

Collage, scotch, texte tapé, photocopie contrastée : fait main et sincère.

**Pour :** Pages perso, projets étudiants, collectifs, pages « à propos ».

## Typographie

Machine à écrire (Special Elite, Courier Prime) + titres découpés (mélange de polices assumé sur 1-2 mots).

## Palette

```css
:root {
  --bg: #efede8;
  --ink: #111;
  --tape: rgba(255,235,150,.75);
  --accent: #e4002b;
}
```

## Mise en page

Éléments légèrement tournés (rotate(-1.5deg)), morceaux de scotch en pseudo-éléments, images en noir et blanc à fort contraste.

## Mouvement

Aucune ou petits « tremblements » au survol.

## À faire

- Rotation légère et variée, jamais identique
- Garder le texte courant droit et lisible

## À éviter

- Tout tourner
- Collage illisible sur mobile

## Références

- Riot grrrl zines (archives)
- are.na : zine collections
- Pentagram : Paula Scher, affiches

## Consigne pour Claude

> Applique le style « Zine photocopié » : collage, scotch, texte tapé, photocopie contrastée : fait main et sincère. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
