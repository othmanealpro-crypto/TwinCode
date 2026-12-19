---
name: Fonctionnalisme Braun / Dieter Rams
slug: dieter-rams
niche: niche
summary: Moins mais mieux : interface comme un appareil, boutons physiques, un orange pour l'action.
keywords: outil, produit, fonctionnel, rams
---

# Fonctionnalisme Braun / Dieter Rams

Moins mais mieux : interface comme un appareil, boutons physiques, un orange pour l'action.

**Pour :** Outils, réglages, calculatrices, petites apps utilitaires.

## Typographie

Sans neutre (Akzidenz, Inter, Söhne), petites capitales pour les étiquettes.

## Palette

```css
:root {
  --bg: #e9e7e2;
  --panel: #f6f5f2;
  --ink: #2a2a28;
  --accent: #e5541b;
  --line: #c9c6bf;
}
```

## Mise en page

Panneaux alignés comme une façade d'appareil, contrôles regroupés par fonction, étiquettes sous les contrôles.

## Mouvement

Boutons qui s'enfoncent (inset shadow 1px), 60-90ms.

## À faire

- Chaque élément a une fonction
- Une couleur d'action unique
- Étiquettes courtes en petites capitales

## À éviter

- Décoration sans fonction
- Plus de deux niveaux de gris de fond

## Références

- Braun ET66 / T3
- Teenage Engineering
- Dieter Rams, Ten Principles

## Consigne pour Claude

> Applique le style « Fonctionnalisme Braun / Dieter Rams » : moins mais mieux : interface comme un appareil, boutons physiques, un orange pour l'action. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
