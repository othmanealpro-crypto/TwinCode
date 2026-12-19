---
name: Plan technique (blueprint)
slug: blueprint-technical
niche: niche
summary: Fond bleu de plan, traits fins, cotes et annotations, rigueur d'ingénieur.
keywords: technique, schéma, architecture, ingénieur
---

# Plan technique (blueprint)

Fond bleu de plan, traits fins, cotes et annotations, rigueur d'ingénieur.

**Pour :** Docs d'architecture, présentations de systèmes, portfolio d'ingénieur (microservices !).

## Typographie

Mono étroite (IBM Plex Mono, Iosevka) en capitales pour les cotes, sans technique pour le texte.

## Palette

```css
:root {
  --bg: #0f3460;
  --ink: #e6f0ff;
  --grid: rgba(230,240,255,.12);
  --accent: #ffd166;
}
```

## Mise en page

Grille de fond en background-image linear-gradient, schémas SVG avec flèches de cote, cartouche en bas à droite.

## Mouvement

Traits qui se dessinent (stroke-dashoffset) une seule fois.

## À faire

- Chaque schéma a une légende et une échelle
- Annotations qui pointent vers l'élément

## À éviter

- Mélanger avec des photos
- Polices fantaisie

## Références

- blueprint.js (nom seulement)
- Ciechanowski, articles interactifs
- Exploded view drawings

## Consigne pour Claude

> Applique le style « Plan technique (blueprint) » : fond bleu de plan, traits fins, cotes et annotations, rigueur d'ingénieur. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
