---
name: Esthétique terminal
slug: terminal-cli
niche: connu
summary: Police mono, curseur, prompts, couleurs ANSI : l'interface parle comme un shell.
keywords: mono, dev, cli, hacker
---

# Esthétique terminal

Police mono, curseur, prompts, couleurs ANSI : l'interface parle comme un shell.

**Pour :** Portfolios de dev, docs d'outils, pages de statut.

## Typographie

Mono partout (JetBrains Mono, Berkeley Mono, IBM Plex Mono), 15px, interlignage 1.6.

## Palette

```css
:root {
  --bg: #0d0f0c;
  --ink: #d8e1c8;
  --accent: #9be564;
  --warn: #f2c14e;
  --mute: #6b7563;
}
```

## Mise en page

Une colonne de 80 caractères, sections préfixées par $ ou >, liens soulignés.

## Mouvement

Texte tapé uniquement sur le premier titre, respecter prefers-reduced-motion.

## À faire

- Rester lisible (pas de vert fluo sur noir pur pour le texte long)
- Raccourcis clavier réels

## À éviter

- Effets CRT partout
- Texte tapé lettre par lettre sur tout le contenu

## Références

- charm.sh
- brutalist-web.design
- rauno.me

## Consigne pour Claude

> Applique le style « Esthétique terminal » : police mono, curseur, prompts, couleurs ANSI : l'interface parle comme un shell. Utilise les variables CSS ci-dessus,
> respecte la section « À éviter », garde un contraste WCAG AA et `prefers-reduced-motion`.
