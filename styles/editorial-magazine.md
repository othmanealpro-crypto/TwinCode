---
name: Éditorial magazine
slug: editorial-magazine
niche: connu
summary: Serif expressive, colonnes, chapô, lettrines : on lit plus qu'on ne clique.
keywords: serif, lecture, blog, article
---

# Éditorial magazine

Serif expressive, colonnes, chapô, lettrines : on lit plus qu'on ne clique.

**Pour :** Blogs, études de cas, pages de projet, portfolio d'écriture.

## Typographie

Serif de titrage (Fraunces, GT Sectra, Playfair Display utilisé avec retenue) + serif de texte (Source Serif, Newsreader) à 19-21px, interlignage 1.55.

## Palette

```css
:root {
  --bg: #fbf8f3;
  --ink: #1b1a17;
  --accent: #9b2c2c;
  --mute: #6f6a60;
}
```

## Mise en page

Colonne de lecture 62-70 caractères, images pleine largeur qui cassent la colonne, légendes en petites capitales.

## Mouvement

Apparition des images au scroll en opacité seulement, 300ms.

## À faire

- Une vraie hiérarchie : surtitre, titre, chapô, corps
- Citations en exergue
- Dates et auteurs visibles

## À éviter

- Cartes partout
- Boutons fantômes en série
- Texte centré long

## Références

- The Pudding
- Works in Progress
- nytimes.com : longreads

## Consigne pour Claude

> Applique le style « Éditorial magazine » : serif expressive, colonnes, chapô, lettrines : on lit plus qu'on ne clique. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
