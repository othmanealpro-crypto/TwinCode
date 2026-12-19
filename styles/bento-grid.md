---
name: Grille bento
slug: bento-grid
niche: connu
summary: Tuiles de tailles différentes dans une grille dense, chaque tuile raconte une chose.
keywords: grille, tuiles, dashboard, portfolio
---

# Grille bento

Tuiles de tailles différentes dans une grille dense, chaque tuile raconte une chose.

**Pour :** Pages d'accueil de portfolio, présentation de fonctionnalités, tableaux de bord perso.

## Typographie

Sans-serif neutre (Geist, Inter), chiffres tabulaires pour les stats.

## Palette

```css
:root {
  --bg: #f5f5f4;
  --tile: #ffffff;
  --ink: #0c0a09;
  --accent: #2563eb;
  --radius: 20px;
}
```

## Mise en page

CSS grid avec grid-auto-flow:dense, 4 colonnes desktop, 1-2 mobile. Gap 12-16px uniforme.

## Mouvement

Survol : légère élévation (translateY(-2px)) 150ms.

## À faire

- Une idée par tuile
- Varier les contenus : chiffre, image, citation, carte
- Tuile la plus importante en 2x2

## À éviter

- Toutes les tuiles de la même taille
- Remplir chaque tuile de texte

## Références

- apple.com (pages produit)
- bento.me
- linear.app/features

## Consigne pour Claude

> Applique le style « Grille bento » : tuiles de tailles différentes dans une grille dense, chaque tuile raconte une chose. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
