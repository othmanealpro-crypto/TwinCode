---
name: SaaS calme (à la Linear)
slug: quiet-saas
niche: connu
summary: Sombre ou clair très neutre, précision au pixel, dégradés subtils, densité d'outil pro.
keywords: saas, dashboard, outil, pro, sombre
---

# SaaS calme (à la Linear)

Sombre ou clair très neutre, précision au pixel, dégradés subtils, densité d'outil pro.

**Pour :** Dashboards, outils internes (dashboard médical !), apps de productivité.

## Typographie

Inter Display / Geist, 13-14px dans l'app, chiffres tabulaires, graisses 400/500.

## Palette

```css
:root {
  --bg: #0b0b0c;
  --panel: #141416;
  --ink: #e7e7ea;
  --mute: #8a8a93;
  --accent: #5e6ad2;
  --line: #232327;
}
```

## Mise en page

Barre latérale fine, listes denses, raccourcis clavier partout, hairlines à la place des cartes.

## Mouvement

120-180ms ease-out, listes qui glissent de 4px, jamais plus.

## À faire

- Raccourcis clavier visibles (kbd)
- Hairlines 1px plutôt que cartes
- États vides utiles

## À éviter

- Dégradés arc-en-ciel
- Illustrations 3D génériques

## Références

- linear.app
- raycast.com
- vercel.com/dashboard

## Consigne pour Claude

> Applique le style « SaaS calme (à la Linear) » : sombre ou clair très neutre, précision au pixel, dégradés subtils, densité d'outil pro. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
