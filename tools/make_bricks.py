"""Génère styles/bricks.json : les briques de l'atelier de styles (onglet Styles > Atelier).

Chaque brique appartient à une catégorie. Les catégories « une seule » n'acceptent qu'une brique
(deux palettes se contredisent) ; « plusieurs » se cumulent (effets).
Une brique porte :
  - vars  : jetons CSS (custom properties) appliqués à l'aperçu et copiés dans la consigne ;
  - attr  : réglage de l'aperçu (data-<catégorie>=<valeur>), interprété par la feuille de l'atelier ;
  - rule  : la règle en français que Claude devra suivre dans le projet ;
  - src   : dépôt GitHub d'origine et sa licence (uniquement des licences libres), ou "twincode" si la brique est maison.
Les couleurs reprises de palettes publiées sont citées telles quelles ; les valeurs « dérivées » sont signalées.

    python tools/make_bricks.py
"""
import json
from pathlib import Path

GH = "https://github.com/"

CATS = [
    # clé, libellé, une seule ?, aide
    ("palette", "Palette", True, "Les couleurs de fond, de texte, d'accent et des séries de graphiques."),
    ("typo", "Typographie", True, "Les familles de polices du texte, des titres et des chiffres."),
    ("layout", "Mise en page", True, "Comment l'écran est découpé : barre latérale, menu en haut, grille bento…"),
    ("forme", "Forme", True, "Le rayon des coins, partout."),
    ("densite", "Densité", True, "L'espace entre et dans les éléments."),
    ("cartes", "Cartes", True, "L'enveloppe des blocs : bordure, ombre, verre, brutal…"),
    ("boutons", "Boutons", True, "Le style des boutons principaux et secondaires."),
    ("graphe", "Graphiques", True, "La forme de visualisation par défaut des séries."),
    ("tableau", "Tableaux", True, "La façon d'afficher les lignes de données."),
    ("nav", "Navigation", True, "Les onglets et le menu de sections."),
    ("motion", "Mouvement", True, "Durées, courbes et entrée des éléments."),
    ("effets", "Effets", False, "Des touches d'ambiance qui se cumulent. Une ou deux suffisent."),
]


def pal(id, name, desc, repo, lic, bg, surface, ink, mute, line, accent, accent_ink, c, dark, derived=""):
    return {
        "id": id, "cat": "palette", "name": name, "desc": desc,
        "src": {"repo": repo, "url": GH + repo if repo != "twincode" else "", "license": lic},
        "vars": {"--bg": bg, "--surface": surface, "--ink": ink, "--mute": mute, "--line": line,
                 "--accent": accent, "--accent-ink": accent_ink,
                 "--c1": c[0], "--c2": c[1], "--c3": c[2], "--c4": c[3]},
        "tags": ["sombre" if dark else "clair"],
        "rule": f"Palette {name} ({'sombre' if dark else 'claire'}). Fond --bg, blocs --surface, texte --ink, texte secondaire --mute, "
                f"traits --line, action principale --accent. Séries de graphiques dans l'ordre --c1 → --c4, jamais recyclées."
                + (f" {derived}" if derived else ""),
    }


BRICKS = [
    # ---------- palettes
    pal("nord", "Nord", "Bleus arctiques, calme et lisible.", "nordtheme/nord", "MIT",
        "#2E3440", "#3B4252", "#ECEFF4", "#D8DEE9", "#434C5E", "#88C0D0", "#2E3440",
        ["#88C0D0", "#A3BE8C", "#EBCB8B", "#B48EAD"], True),
    pal("dracula", "Dracula", "Violet et rose sur fond nuit.", "dracula/dracula-theme", "MIT",
        "#282A36", "#343746", "#F8F8F2", "#B6BCD6", "#44475A", "#BD93F9", "#282A36",
        ["#BD93F9", "#50FA7B", "#FFB86C", "#8BE9FD"], True, "Le gris secondaire #B6BCD6 est éclairci depuis #6272A4 pour rester lisible."),
    pal("latte", "Catppuccin Latte", "Pastels doux sur fond clair.", "catppuccin/palette", "MIT",
        "#EFF1F5", "#FFFFFF", "#4C4F69", "#6C6F85", "#CCD0DA", "#8839EF", "#FFFFFF",
        ["#1E66F5", "#40A02B", "#FE640B", "#8839EF"], False),
    pal("mocha", "Catppuccin Mocha", "Pastels sur fond moka.", "catppuccin/palette", "MIT",
        "#1E1E2E", "#313244", "#CDD6F4", "#A6ADC8", "#45475A", "#CBA6F7", "#1E1E2E",
        ["#89B4FA", "#A6E3A1", "#FAB387", "#CBA6F7"], True),
    pal("dawn", "Rosé Pine Dawn", "Papier chaud, rose et pin.", "rose-pine/rose-pine-theme", "MIT",
        "#FAF4ED", "#FFFAF3", "#575279", "#797593", "#DFDAD9", "#286983", "#FFFAF3",
        ["#286983", "#D7827E", "#EA9D34", "#907AA9"], False),
    pal("rosepine", "Rosé Pine", "Nuit violette, accents poudrés.", "rose-pine/rose-pine-theme", "MIT",
        "#191724", "#1F1D2E", "#E0DEF4", "#908CAA", "#26233A", "#C4A7E7", "#191724",
        ["#9CCFD8", "#EBBCBA", "#F6C177", "#C4A7E7"], True),
    pal("tokyo", "Tokyo Night", "Néons froids d'une ville la nuit.", "folke/tokyonight.nvim", "Apache-2.0",
        "#1A1B26", "#24283B", "#C0CAF5", "#A9B1D6", "#292E42", "#7AA2F7", "#1A1B26",
        ["#7AA2F7", "#9ECE6A", "#FF9E64", "#BB9AF7"], True),
    pal("solarized", "Solarized Light", "Le classique scientifique, crème et cyan.", "altercation/solarized", "MIT",
        "#FDF6E3", "#FFFBEF", "#586E75", "#6C7F86", "#E4DDC8", "#1B6AA5", "#FFFFFF",
        ["#268BD2", "#859900", "#B58900", "#D33682"], False, "La surface #FFFBEF et le trait #E4DDC8 sont dérivés de base3/base2."),
    pal("radix", "Radix Slate + Indigo", "Gris neutres précis, accent indigo.", "radix-ui/colors", "MIT",
        "#FCFCFD", "#FFFFFF", "#1C2024", "#60646C", "#E0E1E6", "#3E63DD", "#FFFFFF",
        ["#3E63DD", "#12A594", "#FFC53D", "#E93D82"], False),
    pal("primer", "Primer (GitHub)", "Sobre, dense, conçu pour le code.", "primer/primitives", "MIT",
        "#F6F8FA", "#FFFFFF", "#1F2328", "#59636E", "#D1D9E0", "#0969DA", "#FFFFFF",
        ["#0969DA", "#1A7F37", "#9A6700", "#8250DF"], False),
    pal("carbon", "Carbon g10", "Le gris industriel d'IBM, très lisible.", "carbon-design-system/carbon", "Apache-2.0",
        "#F4F4F4", "#FFFFFF", "#161616", "#525252", "#E0E0E0", "#0F62FE", "#FFFFFF",
        ["#6929C4", "#1192E8", "#005D5D", "#9F1853"], False),
    pal("carbon100", "Carbon g100", "La même rigueur en sombre.", "carbon-design-system/carbon", "Apache-2.0",
        "#161616", "#262626", "#F4F4F4", "#C6C6C6", "#393939", "#78A9FF", "#161616",
        ["#8A3FFC", "#33B1FF", "#007D79", "#FF7EB6"], True),
    pal("tabler", "Tabler", "Admin clair et net, bleu franc.", "tabler/tabler", "MIT",
        "#F6F8FB", "#FFFFFF", "#182433", "#6C7A91", "#DCE1E7", "#066FD1", "#FFFFFF",
        ["#066FD1", "#2FB344", "#F59F00", "#D63939"], False),
    pal("brutal-pal", "Néo-brutal", "Bleu pervenche, noir franc, fond lavande.", "ekmas/neobrutalism-components", "MIT",
        "#DFE5F2", "#FFFFFF", "#000000", "#333333", "#000000", "#88AAEE", "#000000",
        ["#88AAEE", "#FFDC58", "#A3E636", "#FF6B6B"], False, "Inspiré du thème par défaut ; les couleurs de séries 2 à 4 sont des ajouts."),
    pal("win98", "Windows 98", "Gris biseauté sur bureau sarcelle.", "jdan/98.css", "MIT",
        "#008080", "#C0C0C0", "#000000", "#404040", "#808080", "#000080", "#FFFFFF",
        ["#000080", "#008000", "#808000", "#800080"], False),
    pal("nes", "NES", "Couleurs 8 bits franches.", "nostalgic-css/NES.css", "MIT",
        "#FFFFFF", "#FFFFFF", "#212529", "#4A4F55", "#212529", "#209CEE", "#212529",
        ["#209CEE", "#92CC41", "#F7D51D", "#E76E55"], False),
    pal("terre", "Terre cuite", "Ocres et vert sauge, chaleureux.", "twincode", "maison",
        "#F3EEE6", "#FBF8F3", "#2B241D", "#76695B", "#DDD3C4", "#B5552B", "#FFFFFF",
        ["#B5552B", "#5F7D5B", "#C99A3B", "#4E6E8E"], False),

    # ---------- typo
    {"id": "t-system", "cat": "typo", "name": "Système", "desc": "La police du système, rapide et familière.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-sans-serif,-apple-system,system-ui,'Segoe UI',Roboto,sans-serif", "--font-head": "var(--font)", "--font-num": "var(--font)", "--head-w": "650", "--track": "-.01em"},
     "rule": "Police système partout. Titres en 650, chiffres en chiffres tabulaires (font-variant-numeric: tabular-nums)."},
    {"id": "t-inter", "cat": "typo", "name": "Inter", "desc": "La sans-serif des interfaces modernes.", "src": {"repo": "rsms/inter", "url": GH + "rsms/inter", "license": "OFL-1.1"},
     "vars": {"--font": "'Inter',ui-sans-serif,system-ui,sans-serif", "--font-head": "'Inter Display','Inter',ui-sans-serif,system-ui,sans-serif", "--font-num": "var(--font)", "--head-w": "700", "--track": "-.02em"},
     "rule": "Inter pour le texte, Inter Display pour les titres (approche -0.02em). Activer les chiffres tabulaires (font-feature-settings: 'tnum'). Auto-héberger la police plutôt que dépendre d'un CDN."},
    {"id": "t-plex", "cat": "typo", "name": "IBM Plex", "desc": "Plex Sans pour le texte, Plex Mono pour les chiffres.", "src": {"repo": "IBM/plex", "url": GH + "IBM/plex", "license": "OFL-1.1"},
     "vars": {"--font": "'IBM Plex Sans',ui-sans-serif,system-ui,sans-serif", "--font-head": "'IBM Plex Sans',ui-sans-serif,system-ui,sans-serif", "--font-num": "'IBM Plex Mono',ui-monospace,Menlo,monospace", "--head-w": "600", "--track": "0"},
     "rule": "IBM Plex Sans pour le texte et les titres (600), IBM Plex Mono pour les valeurs chiffrées et le code."},
    {"id": "t-geist", "cat": "typo", "name": "Geist", "desc": "Géométrique et technique, avec sa mono.", "src": {"repo": "vercel/geist-font", "url": GH + "vercel/geist-font", "license": "OFL-1.1"},
     "vars": {"--font": "'Geist',ui-sans-serif,system-ui,sans-serif", "--font-head": "'Geist',ui-sans-serif,system-ui,sans-serif", "--font-num": "'Geist Mono',ui-monospace,Menlo,monospace", "--head-w": "600", "--track": "-.02em"},
     "rule": "Geist pour le texte et les titres, Geist Mono pour les chiffres, identifiants et code."},
    {"id": "t-editorial", "cat": "typo", "name": "Éditorial", "desc": "Titres à empattements, texte sans-serif.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-sans-serif,-apple-system,system-ui,sans-serif", "--font-head": "'Iowan Old Style','Charter',Georgia,ui-serif,serif", "--font-num": "var(--font)", "--head-w": "600", "--track": "-.01em"},
     "rule": "Titres en serif (Iowan Old Style / Charter / Georgia), texte courant en sans-serif système. Les grands chiffres peuvent aussi être en serif."},
    {"id": "t-mono", "cat": "typo", "name": "Mono partout", "desc": "Tout en chasse fixe, esprit terminal.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-monospace,'SF Mono','JetBrains Mono',Menlo,monospace", "--font-head": "var(--font)", "--font-num": "var(--font)", "--head-w": "700", "--track": "0"},
     "rule": "Une seule police à chasse fixe pour tout. Hiérarchie par la graisse et la casse, pas par la taille."},
    {"id": "t-pixel", "cat": "typo", "name": "Pixel", "desc": "Titres 8 bits, texte lisible à côté.", "src": {"repo": "nostalgic-css/NES.css", "url": GH + "nostalgic-css/NES.css", "license": "MIT (police Press Start 2P : OFL)"},
     "vars": {"--font": "ui-monospace,Menlo,monospace", "--font-head": "'Press Start 2P',ui-monospace,monospace", "--font-num": "'Press Start 2P',ui-monospace,monospace", "--head-w": "400", "--track": "0"},
     "rule": "Press Start 2P réservée aux titres et grands chiffres (taille ≥ 12px) ; tout le texte courant reste en mono lisible."},

    # ---------- layout
    {"id": "l-sidebar", "cat": "layout", "name": "Barre latérale", "desc": "Menu fixe à gauche, contenu à droite.", "attr": "sidebar", "src": {"repo": "ColorlibHQ/AdminLTE", "url": GH + "ColorlibHQ/AdminLTE", "license": "MIT"},
     "rule": "Barre latérale fixe de 220–260px à gauche avec les sections, contenu défilant à droite. Sous 900px, la barre devient un tiroir ouvert par un bouton."},
    {"id": "l-topnav", "cat": "layout", "name": "Menu en haut", "desc": "Barre horizontale, contenu centré.", "attr": "topnav", "src": {"repo": "tabler/tabler", "url": GH + "tabler/tabler", "license": "MIT"},
     "rule": "Barre de navigation horizontale en haut, contenu centré dans une largeur max de 1200–1280px."},
    {"id": "l-bento", "cat": "layout", "name": "Grille bento", "desc": "Tuiles de tailles variées sur une grille.", "attr": "bento", "src": {"repo": "twincode", "license": "maison"},
     "rule": "Grille de 12 colonnes ; tuiles de 3, 4, 6 ou 8 colonnes selon l'importance. La tuile clé est la plus grande, en haut à gauche."},
    {"id": "l-rail", "cat": "layout", "name": "Rail d'icônes", "desc": "Rail fin d'icônes + contenu large.", "attr": "rail", "src": {"repo": "shadcn-ui/ui", "url": GH + "shadcn-ui/ui", "license": "MIT"},
     "rule": "Rail vertical de 56–64px avec icônes et info-bulles, déplié en barre latérale au survol ou au clic (comme le sidebar repliable de shadcn/ui)."},
    {"id": "l-split", "cat": "layout", "name": "Liste-détail", "desc": "Liste à gauche, détail à droite.", "attr": "split", "src": {"repo": "twincode", "license": "maison"},
     "rule": "Deux volets : liste filtrable (320–380px) et détail de l'élément sélectionné. Sur mobile, le détail remplace la liste."},

    # ---------- forme
    {"id": "f-carre", "cat": "forme", "name": "Carré", "desc": "0 px, net et technique.", "vars": {"--radius": "0px", "--radius-s": "0px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Aucun coin arrondi."},
    {"id": "f-doux", "cat": "forme", "name": "Doux", "desc": "6 px, discret.", "vars": {"--radius": "6px", "--radius-s": "4px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Coins de 6px sur les blocs, 4px sur les petits éléments."},
    {"id": "f-rond", "cat": "forme", "name": "Arrondi", "desc": "12 px, amical.", "vars": {"--radius": "12px", "--radius-s": "8px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Coins de 12px sur les blocs, 8px sur les boutons et champs."},
    {"id": "f-galet", "cat": "forme", "name": "Galet", "desc": "20 px, très doux, boutons en pilule.", "vars": {"--radius": "20px", "--radius-s": "999px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Coins de 20px sur les blocs ; boutons, badges et champs en pilule."},

    # ---------- densité
    {"id": "d-compact", "cat": "densite", "name": "Compacte", "desc": "Beaucoup d'infos à l'écran.", "vars": {"--gap": "8px", "--pad": "10px", "--fs": "13px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Grille de 4px ; espaces de 8px entre blocs, 10px dedans ; texte 13px. Hauteur de ligne de tableau 32px."},
    {"id": "d-normal", "cat": "densite", "name": "Normale", "desc": "L'équilibre par défaut.", "vars": {"--gap": "14px", "--pad": "16px", "--fs": "14px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Grille de 4/8px ; espaces de 14–16px ; texte 14px. Hauteur de ligne de tableau 40px."},
    {"id": "d-aere", "cat": "densite", "name": "Aérée", "desc": "Respiration, peu d'éléments.", "vars": {"--gap": "22px", "--pad": "24px", "--fs": "15px"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Grille de 8px ; espaces de 24px ; texte 15px ; une idée par bloc."},

    # ---------- cartes
    {"id": "c-plat", "cat": "cartes", "name": "À plat", "desc": "Fond seul, sans bordure.", "attr": "flat", "src": {"repo": "twincode", "license": "maison"}, "rule": "Blocs distingués par la seule couleur de surface, sans bordure ni ombre."},
    {"id": "c-borde", "cat": "cartes", "name": "Bordées", "desc": "Trait fin, aucune ombre.", "attr": "border", "src": {"repo": "primer/primitives", "url": GH + "primer/primitives", "license": "MIT"}, "rule": "Bordure 1px var(--line), pas d'ombre. L'élévation se fait par la bordure d'abord."},
    {"id": "c-eleve", "cat": "cartes", "name": "Élevées", "desc": "Ombre douce et diffuse.", "attr": "raised", "src": {"repo": "argyleink/open-props", "url": GH + "argyleink/open-props", "license": "MIT"},
     "rule": "Bordure 1px très légère + ombre douce en deux couches (proche de --shadow-2 d'Open Props) : 0 1px 2px rgb(0 0 0/.06), 0 6px 16px -6px rgb(0 0 0/.12)."},
    {"id": "c-verre", "cat": "cartes", "name": "Verre", "desc": "Translucide et flouté.", "attr": "glass", "src": {"repo": "twincode", "license": "maison"},
     "rule": "Surface translucide (blanc ou noir à 55–65 %), backdrop-filter: blur(20px) saturate(160%), liseré clair de 1px. Fournir un repli opaque si backdrop-filter n'est pas supporté ou si prefers-reduced-transparency est actif."},
    {"id": "c-brutal", "cat": "cartes", "name": "Brutales", "desc": "Bordure noire et ombre décalée.", "attr": "brutal", "src": {"repo": "ekmas/neobrutalism-components", "url": GH + "ekmas/neobrutalism-components", "license": "MIT"},
     "rule": "Bordure 2px var(--ink) et ombre pleine décalée 4px 4px 0 var(--ink), sans flou. Au survol, l'élément se déplace de 2px vers l'ombre."},
    {"id": "c-biseau", "cat": "cartes", "name": "Biseau 98", "desc": "Relief gris façon Windows 98.", "attr": "bevel", "src": {"repo": "jdan/98.css", "url": GH + "jdan/98.css", "license": "MIT"},
     "rule": "Relief biseauté : bordures claires en haut/gauche et sombres en bas/droite (box-shadow inset), barre de titre en dégradé --accent."},
    {"id": "c-creuse", "cat": "cartes", "name": "Creusées", "desc": "Légèrement enfoncées dans le fond.", "attr": "inset", "src": {"repo": "twincode", "license": "maison"}, "rule": "Fond un ton plus sombre que la page et ombre intérieure légère ; réservé aux zones de saisie ou de données."},

    # ---------- boutons
    {"id": "b-plein", "cat": "boutons", "name": "Plein", "desc": "Accent plein, contour fantôme pour le secondaire.", "attr": "solid", "src": {"repo": "shadcn-ui/ui", "url": GH + "shadcn-ui/ui", "license": "MIT"},
     "rule": "Primaire plein var(--accent) / texte var(--accent-ink) ; secondaire en contour 1px ; un seul primaire par zone ; libellés qui commencent par un verbe."},
    {"id": "b-tonal", "cat": "boutons", "name": "Tonal", "desc": "Fond teinté léger, texte accent.", "attr": "tonal", "src": {"repo": "radix-ui/colors", "url": GH + "radix-ui/colors", "license": "MIT"},
     "rule": "Primaire en fond accent à 14 % d'opacité et texte accent ; plus doux qu'un bouton plein, idéal en tableau de bord chargé."},
    {"id": "b-brutal", "cat": "boutons", "name": "Brutal", "desc": "Bordure noire, ombre qui s'écrase au clic.", "attr": "brutal", "src": {"repo": "ekmas/neobrutalism-components", "url": GH + "ekmas/neobrutalism-components", "license": "MIT"},
     "rule": "Bordure 2px noire, ombre 3px 3px 0 ; au clic, translation de 3px et ombre nulle (le bouton « s'enfonce »)."},
    {"id": "b-98", "cat": "boutons", "name": "Biseau 98", "desc": "Bouton gris en relief.", "attr": "bevel", "src": {"repo": "jdan/98.css", "url": GH + "jdan/98.css", "license": "MIT"},
     "rule": "Bouton gris en relief ; à l'appui le biseau s'inverse ; focus en pointillé à l'intérieur."},
    {"id": "b-pixel", "cat": "boutons", "name": "Pixel", "desc": "Bords en escalier 8 bits.", "attr": "pixel", "src": {"repo": "nostalgic-css/NES.css", "url": GH + "nostalgic-css/NES.css", "license": "MIT"},
     "rule": "Bords crénelés (box-shadow en escalier), ombre basse intérieure plus sombre, aucun arrondi."},
    {"id": "b-lien", "cat": "boutons", "name": "Discret", "desc": "Texte souligné à l'approche.", "attr": "ghost", "src": {"repo": "twincode", "license": "maison"},
     "rule": "Boutons fantômes : texte accent, fond au survol seulement ; pour les interfaces très calmes."},

    # ---------- graphiques
    {"id": "g-barres", "cat": "graphe", "name": "Barres", "desc": "Comparer des quantités.", "attr": "bars", "src": {"repo": "tremorlabs/tremor", "url": GH + "tremorlabs/tremor", "license": "Apache-2.0"},
     "rule": "Barres fines à bouts arrondis de 4px posées sur la ligne de base, une seule couleur par série, info-bulle au survol, grille et axes discrets, vue tableau disponible."},
    {"id": "g-ligne", "cat": "graphe", "name": "Courbe", "desc": "Suivre une évolution.", "attr": "line", "src": {"repo": "tremorlabs/tremor", "url": GH + "tremorlabs/tremor", "license": "Apache-2.0"},
     "rule": "Courbes de 2px, points ≥ 8px au survol seulement, réticule + info-bulle, libellés en bout de ligne quand il y a ≤ 4 séries."},
    {"id": "g-aire", "cat": "graphe", "name": "Aire", "desc": "Évolution d'un volume.", "attr": "area", "src": {"repo": "tremorlabs/tremor", "url": GH + "tremorlabs/tremor", "license": "Apache-2.0"},
     "rule": "Aire en dégradé vertical de la couleur de série (35 % → 0 %), trait de 2px au-dessus, une seule série par graphique ou petits multiples."},
    {"id": "g-anneau", "cat": "graphe", "name": "Anneau", "desc": "Une part d'un tout.", "attr": "donut", "src": {"repo": "twincode", "license": "maison"},
     "rule": "Anneau seulement pour une part d'un tout (≤ 4 parts), valeur au centre, légende avec libellés et pourcentages."},

    # ---------- tableaux
    {"id": "tb-lignes", "cat": "tableau", "name": "Lignes fines", "desc": "Séparateurs horizontaux seuls.", "attr": "lines", "src": {"repo": "primer/primitives", "url": GH + "primer/primitives", "license": "MIT"}, "rule": "Séparateurs horizontaux 1px, pas de bordures verticales, chiffres alignés à droite en tabulaires."},
    {"id": "tb-zebre", "cat": "tableau", "name": "Zébré", "desc": "Une ligne sur deux teintée.", "attr": "zebra", "src": {"repo": "tabler/tabler", "url": GH + "tabler/tabler", "license": "MIT"}, "rule": "Lignes alternées teintées (surface un ton plus sombre), en-tête collant, survol de ligne visible."},
    {"id": "tb-cartes", "cat": "tableau", "name": "Lignes en cartes", "desc": "Chaque ligne est une petite carte.", "attr": "cards", "src": {"repo": "twincode", "license": "maison"}, "rule": "Chaque ligne est une carte espacée ; se replie en liste empilée sur mobile."},

    # ---------- nav
    {"id": "n-souligne", "cat": "nav", "name": "Onglets soulignés", "desc": "Trait sous l'onglet actif.", "attr": "underline", "src": {"repo": "primer/primitives", "url": GH + "primer/primitives", "license": "MIT"}, "rule": "Onglets texte, l'actif souligné de 2px var(--accent)."},
    {"id": "n-pilules", "cat": "nav", "name": "Pilules", "desc": "L'actif dans une pastille.", "attr": "pills", "src": {"repo": "saadeghi/daisyui", "url": GH + "saadeghi/daisyui", "license": "MIT"}, "rule": "Onglets en pastilles ; l'actif a un fond accent teinté."},
    {"id": "n-segment", "cat": "nav", "name": "Segmenté", "desc": "Contrôle segmenté façon iOS.", "attr": "segment", "src": {"repo": "twincode", "license": "maison"}, "rule": "Contrôle segmenté : rail gris, l'option active est une surface surélevée qui glisse."},

    # ---------- motion
    {"id": "m-aucun", "cat": "motion", "name": "Immobile", "desc": "Aucune animation.", "attr": "none", "vars": {"--dur": "0ms", "--ease": "linear"}, "src": {"repo": "twincode", "license": "maison"}, "rule": "Aucune animation ; changements d'état instantanés."},
    {"id": "m-subtil", "cat": "motion", "name": "Subtil", "desc": "150–200 ms, sortie douce.", "attr": "subtle", "vars": {"--dur": "180ms", "--ease": "cubic-bezier(.25,0,.3,1)"}, "src": {"repo": "argyleink/open-props", "url": GH + "argyleink/open-props", "license": "MIT"},
     "rule": "Transitions de 150–200ms en ease-out (proche de --ease-3 d'Open Props) sur opacity/transform/couleur uniquement ; tout coupé sous prefers-reduced-motion."},
    {"id": "m-ressort", "cat": "motion", "name": "Ressort", "desc": "Petit rebond vivant.", "attr": "spring", "vars": {"--dur": "420ms", "--ease": "cubic-bezier(.5,1.6,.4,.85)"}, "src": {"repo": "argyleink/open-props", "url": GH + "argyleink/open-props", "license": "MIT"},
     "rule": "Courbe ressort (proche de --ease-spring-3 d'Open Props) pour les apparitions et les boutons ; jamais sur les déplacements longs ; coupé sous prefers-reduced-motion."},
    {"id": "m-cascade", "cat": "motion", "name": "Cascade", "desc": "Les blocs entrent l'un après l'autre.", "attr": "stagger", "vars": {"--dur": "320ms", "--ease": "cubic-bezier(.2,.8,.2,1)"}, "src": {"repo": "twincode", "license": "maison"},
     "rule": "Entrée en fondu + montée de 8px, décalée de 40ms par bloc, une seule fois au chargement ; coupée sous prefers-reduced-motion."},

    # ---------- effets
    {"id": "e-grain", "cat": "effets", "name": "Grain", "desc": "Texture papier très légère.", "attr": "grain", "src": {"repo": "twincode", "license": "maison"}, "rule": "Grain SVG (feTurbulence) en surimpression à 4–6 % d'opacité sur le fond, jamais sur le texte."},
    {"id": "e-grille", "cat": "effets", "name": "Grille de fond", "desc": "Quadrillage technique.", "attr": "grid", "src": {"repo": "twincode", "license": "maison"}, "rule": "Quadrillage de 24px en var(--line) à faible opacité sur le fond de page."},
    {"id": "e-aurore", "cat": "effets", "name": "Aurore", "desc": "Halos colorés flous derrière.", "attr": "aurora", "src": {"repo": "twincode", "license": "maison"}, "rule": "Deux ou trois halos radiaux flous des couleurs --c1/--c2 derrière le contenu, animation lente (≥ 30s) coupée sous prefers-reduced-motion."},
    {"id": "e-crt", "cat": "effets", "name": "Lignes CRT", "desc": "Balayage d'écran cathodique.", "attr": "crt", "src": {"repo": "twincode", "license": "maison"}, "rule": "Lignes de balayage horizontales (repeating-linear-gradient 2px) à 6 % sur tout l'écran ; désactivables."},
    {"id": "e-lueur", "cat": "effets", "name": "Lueur", "desc": "Halo autour de l'accent.", "attr": "glow", "src": {"repo": "twincode", "license": "maison"}, "rule": "Halo flou de la couleur accent autour du bouton principal et des valeurs clés uniquement."},
]

# ---------- palettes maison tirées des fiches de styles (styles/*.md) et du répertoire
def mp(id, name, desc, bg, surface, ink, mute, line, accent, accent_ink, c, dark=False, slug=""):
    b = pal(id, name, desc, "twincode", "maison", bg, surface, ink, mute, line, accent, accent_ink, c, dark)
    if slug:
        b["slug"] = slug
    return b


BRICKS += [
    mp("p-anti", "Anti-design", "Blanc, noir et lien bleu d'origine.", "#FFFFFF", "#FFFFFF", "#000000", "#444444", "#000000", "#0000EE", "#FFFFFF", ["#0000EE", "#551A8B", "#FF0000", "#008000"], slug="anti-design"),
    mp("p-archive", "Archive", "Papier crème et vert bibliothèque.", "#F1EEE6", "#FBF9F4", "#1C1B19", "#6F6A5E", "#CFC8B8", "#2F5D50", "#FFFFFF", ["#2F5D50", "#B5552B", "#C99A3B", "#4E6E8E"], slug="archival-index"),
    mp("p-bento", "Bento", "Pierre claire, tuiles blanches, bleu vif.", "#F5F5F4", "#FFFFFF", "#0C0A09", "#57534E", "#E7E5E4", "#2563EB", "#FFFFFF", ["#2563EB", "#16A34A", "#F59E0B", "#DB2777"], slug="bento-grid"),
    mp("p-blueprint", "Blueprint", "Bleu de plan, traits clairs, jaune repère.", "#0F3460", "#123D6E", "#E6F0FF", "#B4C8E6", "#2A5286", "#FFD166", "#0F3460", ["#FFD166", "#7FDBFF", "#FF8FA3", "#B5E48C"], True, slug="blueprint-technical"),
    mp("p-broadsheet", "Broadsheet", "Papier journal, filets noirs, rouge sang.", "#F2EFE8", "#F7F5EF", "#151515", "#555049", "#151515", "#8B0000", "#FFFFFF", ["#151515", "#8B0000", "#6B6B6B", "#B08D57"], slug="broadsheet-newspaper"),
    mp("p-rams", "Dieter Rams", "Gris appareil, orange bouton.", "#E9E7E2", "#F6F5F2", "#2A2A28", "#6B6A66", "#C9C6BF", "#E5541B", "#000000", ["#E5541B", "#2A2A28", "#8C8A84", "#3F7F6E"], slug="dieter-rams"),
    mp("p-magazine", "Magazine", "Crème éditorial, bordeaux.", "#FBF8F3", "#FFFFFF", "#1B1A17", "#6F6A60", "#E6E0D5", "#9B2C2C", "#FFFFFF", ["#9B2C2C", "#2C5282", "#B7791F", "#2F855A"], slug="editorial-magazine"),
    mp("p-ma", "Ma japonais", "Washi, encre, vermillon discret.", "#F3EFE7", "#F8F5EF", "#2B2A27", "#8A8478", "#DDD6C8", "#B7472A", "#FFFFFF", ["#B7472A", "#4A6B5D", "#B8973D", "#5D5A7A"], slug="japanese-ma"),
    mp("p-memphis", "Memphis", "Pastels pop et primaires.", "#FFF6E9", "#FFFFFF", "#1A1A1A", "#4A4A4A", "#1A1A1A", "#FF8FAB", "#1A1A1A", ["#3A86FF", "#FFD23F", "#3BCEAC", "#FF8FAB"], slug="memphis"),
    mp("p-neobrutal", "Néo-brutal orange", "Crème, noir, orange et cyan électriques.", "#FFFBE8", "#FFFFFF", "#000000", "#333333", "#000000", "#FF5C00", "#000000", ["#FF5C00", "#7DF9FF", "#FFD23F", "#A3E636"], slug="neo-brutalism"),
    mp("p-quiet", "Quiet SaaS", "Noir profond, violet calme.", "#0B0B0C", "#141416", "#E7E7EA", "#8A8A93", "#232327", "#5E6AD2", "#FFFFFF", ["#7C85E0", "#4CB782", "#E2A83E", "#D16D9E"], True, slug="quiet-saas"),
    mp("p-riso", "Risograph", "Rose fluo, bleu et jaune d'imprimerie.", "#F7F1E3", "#FBF7EC", "#1F1A17", "#5A524A", "#E2D9C3", "#FF48B0", "#1F1A17", ["#0078BF", "#FF48B0", "#FFE800", "#00A95C"], slug="risograph"),
    mp("p-solar", "Solarpunk", "Feuille, soleil et ciel.", "#F4F1E1", "#FBF9EE", "#23331F", "#5C6B55", "#DCD6BC", "#4F7942", "#FFFFFF", ["#4F7942", "#F2B134", "#7FB7BE", "#C0603A"], slug="solarpunk"),
    mp("p-swiss", "Suisse", "Blanc cassé, noir, rouge drapeau.", "#F4F2EE", "#FFFFFF", "#111111", "#555555", "#111111", "#E30613", "#FFFFFF", ["#E30613", "#111111", "#7A7A7A", "#0057B8"], slug="swiss-international"),
    mp("p-terminal", "Terminal", "Phosphore vert sur noir.", "#0D0F0C", "#141713", "#D8E1C8", "#8E9984", "#252A22", "#9BE564", "#0D0F0C", ["#9BE564", "#F2C14E", "#5FB4E8", "#E56B6F"], True, slug="terminal-cli"),
    mp("p-wabi", "Wabi-sabi", "Argile, mousse, papier.", "#ECE6DA", "#F5F0E6", "#3A332B", "#6E655A", "#D6CCBA", "#A0674B", "#FFFFFF", ["#A0674B", "#6B705C", "#B89B5E", "#5E6B7A"], slug="wabi-sabi"),
    mp("p-zellige", "Zellige", "Émeraude, cobalt, ocre et terre cuite.", "#F6EFE4", "#FFFBF4", "#1E2A2F", "#5B6468", "#E3D7C3", "#0F6E5C", "#FFFFFF", ["#0F6E5C", "#1D4E89", "#C9822B", "#B5532E"], slug="zellige-moroccan"),
    mp("p-zine", "Zine photocopie", "Gris photocopie, rouge tampon.", "#EFEDE8", "#F7F6F2", "#111111", "#4A4A4A", "#111111", "#E4002B", "#FFFFFF", ["#111111", "#E4002B", "#7A7A7A", "#C9A227"], slug="zine-photocopy"),
    mp("p-luxe", "Luxe nuit", "Noir velours et or brossé.", "#0E0E10", "#17171A", "#EDE9E1", "#A39E93", "#2A2A2E", "#C9A54A", "#0E0E10", ["#C9A54A", "#8FA3B8", "#B07A6B", "#7E9C82"], True),
    mp("p-sante", "Santé douce", "Blanc menthe, sarcelle rassurante.", "#F4F8F7", "#FFFFFF", "#12302C", "#4D6461", "#D9E5E2", "#0F766E", "#FFFFFF", ["#0F766E", "#3B82F6", "#F59E0B", "#E11D48"]),
    mp("p-cyber", "Cyberpunk", "Nuit violette, magenta et cyan néon.", "#0A0A12", "#12121E", "#D1F7FF", "#8FA8B8", "#23233A", "#FF2A6D", "#0A0A12", ["#05D9E8", "#FF2A6D", "#F9C80E", "#7B61FF"], True),
    mp("p-mono", "Monochrome", "Noir et blanc stricts, un seul gris.", "#FAFAFA", "#FFFFFF", "#111111", "#666666", "#E5E5E5", "#111111", "#FFFFFF", ["#111111", "#555555", "#999999", "#CCCCCC"]),
    mp("p-kawaii", "Pastel kawaii", "Barbe à papa, menthe, lavande.", "#FFF7FB", "#FFFFFF", "#3D2C3E", "#7A6579", "#F2DDEA", "#B8336F", "#FFFFFF", ["#E85D9C", "#5BC0A8", "#9B8CF2", "#F7B267"]),
    mp("p-foret", "Forêt nocturne", "Vert sapin, mousse et ambre.", "#0F1A14", "#16241C", "#E3EDE4", "#9DB3A3", "#25382C", "#7BC47F", "#0F1A14", ["#7BC47F", "#E0B354", "#6FB1C9", "#D97B66"], True),
    mp("p-sable", "Désert", "Sable, ocre et bleu de Fès.", "#F5EBDC", "#FBF4E9", "#3B2A1E", "#7A6352", "#E6D5BD", "#A8501F", "#FFFFFF", ["#C2622D", "#1F5F8B", "#D9A441", "#6E8B5E"]),

    # ---------- typographies supplémentaires
    {"id": "t-swiss", "cat": "typo", "name": "Grotesque suisse", "desc": "Helvetica, serrée, alignée à gauche.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "'Helvetica Neue',Helvetica,Arial,sans-serif", "--font-head": "'Helvetica Neue',Helvetica,Arial,sans-serif", "--font-num": "var(--font)", "--head-w": "700", "--track": "-.03em"},
     "rule": "Grotesque (Helvetica Neue / Arial) partout, titres en 700 très serrés (-0.03em), tout aligné à gauche sur une grille stricte."},
    {"id": "t-rond", "cat": "typo", "name": "Arrondie", "desc": "Sans-serif ronde et douce.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-rounded,'SF Pro Rounded','Nunito','Varela Round',system-ui,sans-serif", "--font-head": "ui-rounded,'SF Pro Rounded','Nunito',system-ui,sans-serif", "--font-num": "var(--font)", "--head-w": "800", "--track": "-.01em"},
     "rule": "Police arrondie (SF Pro Rounded / Nunito, OFL) ; titres très gras (800) ; ton amical."},
    {"id": "t-display", "cat": "typo", "name": "Serif display", "desc": "Grands titres serif contrastés.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-sans-serif,-apple-system,system-ui,sans-serif", "--font-head": "'Fraunces','Playfair Display','Didot',Georgia,serif", "--font-num": "'Fraunces',Georgia,serif", "--head-w": "600", "--track": "-.02em"},
     "rule": "Titres et grands chiffres en serif display contrasté (Fraunces ou Playfair Display, OFL), texte en sans-serif système."},
    {"id": "t-condense", "cat": "typo", "name": "Condensée", "desc": "Titres étroits et hauts, affiche.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "ui-sans-serif,system-ui,sans-serif", "--font-head": "'Oswald','Barlow Condensed','Arial Narrow',sans-serif", "--font-num": "'Oswald','Arial Narrow',sans-serif", "--head-w": "700", "--track": "0"},
     "rule": "Titres en condensée (Oswald / Barlow Condensed, OFL), souvent en capitales ; texte en sans-serif normale."},
    {"id": "t-times", "cat": "typo", "name": "Serif par défaut", "desc": "Times, comme le web de 1996.", "src": {"repo": "twincode", "license": "maison"},
     "vars": {"--font": "'Times New Roman',Times,serif", "--font-head": "'Times New Roman',Times,serif", "--font-num": "var(--font)", "--head-w": "700", "--track": "0"},
     "rule": "Times New Roman partout, tailles du navigateur, liens bleus soulignés : l'esthétique brute du HTML."},
]

FAMILIES = ["Minimal et SaaS", "Dashboard pro", "Éditorial et print", "Rétro et nostalgie", "Brutal et expérimental", "Tech et développeur", "Ludique et coloré", "Nature et artisanal", "Culture et voyage", "Luxe et sombre"]

R = lambda name, fam, desc, bricks, slug="": {"name": name, "family": fam, "desc": desc, "bricks": bricks, **({"slug": slug} if slug else {})}
REPERTOIRE = [
    # les 18 fiches
    R("Anti-design", "Brutal et expérimental", "HTML brut assumé : Times, liens bleus, aucune décoration.", ["p-anti", "t-times", "l-topnav", "f-carre", "d-compact", "c-plat", "b-lien", "g-barres", "tb-lignes", "n-souligne", "m-aucun"], "anti-design"),
    R("Index d'archive", "Éditorial et print", "Fiches de bibliothèque, numéros, filets fins.", ["p-archive", "t-editorial", "l-sidebar", "f-doux", "d-normal", "c-borde", "b-plein", "g-barres", "tb-lignes", "n-souligne", "m-subtil", "e-grain"], "archival-index"),
    R("Bento", "Minimal et SaaS", "Tuiles de tailles variées, coins très ronds.", ["p-bento", "t-inter", "l-bento", "f-galet", "d-normal", "c-eleve", "b-plein", "g-aire", "tb-cartes", "n-segment", "m-cascade"], "bento-grid"),
    R("Blueprint", "Tech et développeur", "Plan technique : bleu, quadrillage, cotes.", ["p-blueprint", "t-mono", "l-sidebar", "f-carre", "d-compact", "c-borde", "b-tonal", "g-ligne", "tb-lignes", "n-souligne", "m-subtil", "e-grille"], "blueprint-technical"),
    R("Broadsheet", "Éditorial et print", "Quotidien grand format : colonnes, filets, titres serif.", ["p-broadsheet", "t-display", "l-topnav", "f-carre", "d-normal", "c-plat", "b-lien", "g-barres", "tb-lignes", "n-souligne", "m-aucun"], "broadsheet-newspaper"),
    R("Dieter Rams", "Minimal et SaaS", "Moins mais mieux : gris appareil, un orange.", ["p-rams", "t-swiss", "l-topnav", "f-doux", "d-aere", "c-creuse", "b-plein", "g-anneau", "tb-lignes", "n-segment", "m-subtil"], "dieter-rams"),
    R("Magazine", "Éditorial et print", "Grands titres serif, beaucoup de blanc.", ["p-magazine", "t-display", "l-split", "f-carre", "d-aere", "c-plat", "b-lien", "g-ligne", "tb-lignes", "n-souligne", "m-subtil"], "editorial-magazine"),
    R("Ma japonais", "Culture et voyage", "Le vide comme matière, un accent vermillon.", ["p-ma", "t-editorial", "l-topnav", "f-carre", "d-aere", "c-plat", "b-lien", "g-ligne", "tb-lignes", "n-souligne", "m-subtil", "e-grain"], "japanese-ma"),
    R("Memphis", "Ludique et coloré", "Formes pop, contours noirs, couleurs franches.", ["p-memphis", "t-rond", "l-bento", "f-galet", "d-normal", "c-brutal", "b-brutal", "g-barres", "tb-cartes", "n-pilules", "m-ressort"], "memphis"),
    R("Néo-brutalisme", "Brutal et expérimental", "Bordures épaisses, ombres pleines, orange électrique.", ["p-neobrutal", "t-swiss", "l-bento", "f-carre", "d-aere", "c-brutal", "b-brutal", "g-barres", "tb-cartes", "n-pilules", "m-ressort"], "neo-brutalism"),
    R("Quiet SaaS", "Minimal et SaaS", "Sombre et silencieux, violet discret.", ["p-quiet", "t-inter", "l-sidebar", "f-doux", "d-compact", "c-borde", "b-plein", "g-ligne", "tb-lignes", "n-segment", "m-subtil"], "quiet-saas"),
    R("Risograph", "Éditorial et print", "Encres fluo superposées, grain d'imprimerie.", ["p-riso", "t-condense", "l-bento", "f-carre", "d-normal", "c-plat", "b-plein", "g-barres", "tb-zebre", "n-pilules", "m-aucun", "e-grain"], "risograph"),
    R("Solarpunk", "Nature et artisanal", "Optimiste et végétal, formes douces.", ["p-solar", "t-rond", "l-bento", "f-galet", "d-aere", "c-eleve", "b-tonal", "g-aire", "tb-cartes", "n-pilules", "m-ressort"], "solarpunk"),
    R("Suisse international", "Éditorial et print", "Grille stricte, grotesque, rouge.", ["p-swiss", "t-swiss", "l-topnav", "f-carre", "d-normal", "c-plat", "b-plein", "g-barres", "tb-lignes", "n-souligne", "m-aucun", "e-grille"], "swiss-international"),
    R("Terminal", "Tech et développeur", "Ligne de commande, phosphore, balayage CRT.", ["p-terminal", "t-mono", "l-rail", "f-carre", "d-compact", "c-borde", "b-lien", "g-ligne", "tb-lignes", "n-souligne", "m-aucun", "e-crt"], "terminal-cli"),
    R("Wabi-sabi", "Nature et artisanal", "Imparfait, terreux, tranquille.", ["p-wabi", "t-editorial", "l-split", "f-rond", "d-aere", "c-creuse", "b-tonal", "g-aire", "tb-lignes", "n-souligne", "m-subtil", "e-grain"], "wabi-sabi"),
    R("Zellige", "Culture et voyage", "Céramique marocaine : émeraude, cobalt, ocre.", ["p-zellige", "t-display", "l-topnav", "f-rond", "d-normal", "c-eleve", "b-plein", "g-anneau", "tb-zebre", "n-pilules", "m-cascade"], "zellige-moroccan"),
    R("Zine photocopie", "Brutal et expérimental", "Collage, scotch, tampon rouge.", ["p-zine", "t-mono", "l-bento", "f-carre", "d-normal", "c-brutal", "b-brutal", "g-barres", "tb-cartes", "n-pilules", "m-aucun", "e-grain"], "zine-photocopy"),
    # styles tirés des palettes GitHub
    R("Nord calme", "Minimal et SaaS", "Bleus arctiques, rien qui crie.", ["nord", "t-inter", "l-sidebar", "f-rond", "d-normal", "c-plat", "b-tonal", "g-aire", "tb-lignes", "n-segment", "m-subtil"]),
    R("Dracula pro", "Tech et développeur", "Violet nuit pour les outils de dev.", ["dracula", "t-geist", "l-rail", "f-doux", "d-compact", "c-borde", "b-tonal", "g-ligne", "tb-lignes", "n-segment", "m-subtil", "e-lueur"]),
    R("Mocha cosy", "Ludique et coloré", "Pastels chauds sur fond moka.", ["mocha", "t-rond", "l-bento", "f-galet", "d-normal", "c-eleve", "b-tonal", "g-aire", "tb-cartes", "n-pilules", "m-ressort"]),
    R("Aube rosée", "Nature et artisanal", "Papier chaud, rose et pin, très doux.", ["dawn", "t-editorial", "l-split", "f-rond", "d-aere", "c-eleve", "b-tonal", "g-ligne", "tb-lignes", "n-souligne", "m-subtil"]),
    R("Nuit rosée", "Luxe et sombre", "Violet profond, accents poudrés.", ["rosepine", "t-inter", "l-sidebar", "f-rond", "d-normal", "c-borde", "b-tonal", "g-aire", "tb-lignes", "n-segment", "m-subtil", "e-aurore"]),
    R("Labo Solarized", "Dashboard pro", "Lisible longtemps, pensé pour les données.", ["solarized", "t-plex", "l-sidebar", "f-doux", "d-compact", "c-borde", "b-plein", "g-ligne", "tb-zebre", "n-souligne", "m-subtil"]),
    R("GitHub sobre", "Dashboard pro", "Dense, neutre, fait pour travailler.", ["primer", "t-system", "l-topnav", "f-doux", "d-compact", "c-borde", "b-plein", "g-barres", "tb-lignes", "n-souligne", "m-subtil"]),
    R("Admin Tabler", "Dashboard pro", "Back-office clair, menu en haut.", ["tabler", "t-inter", "l-topnav", "f-doux", "d-normal", "c-borde", "b-plein", "g-barres", "tb-zebre", "n-souligne", "m-subtil"]),
    R("Carbon sombre", "Dashboard pro", "Rigueur industrielle en mode nuit.", ["carbon100", "t-plex", "l-sidebar", "f-carre", "d-compact", "c-plat", "b-plein", "g-barres", "tb-zebre", "n-souligne", "m-subtil"]),
    R("Verre nuit", "Luxe et sombre", "Panneaux de verre sur aurore nocturne.", ["tokyo", "t-system", "l-bento", "f-galet", "d-normal", "c-verre", "b-tonal", "g-aire", "tb-lignes", "n-segment", "m-cascade", "e-aurore"]),
    # styles maison supplémentaires
    R("Fintech luxe", "Luxe et sombre", "Noir velours, or, chiffres en serif.", ["p-luxe", "t-display", "l-sidebar", "f-doux", "d-aere", "c-borde", "b-lien", "g-ligne", "tb-lignes", "n-souligne", "m-subtil"]),
    R("Santé rassurante", "Minimal et SaaS", "Clair, sarcelle, formes rondes : inspire confiance.", ["p-sante", "t-rond", "l-sidebar", "f-rond", "d-aere", "c-eleve", "b-plein", "g-aire", "tb-cartes", "n-pilules", "m-subtil"]),
    R("Cyberpunk", "Tech et développeur", "Néons magenta et cyan, balayage CRT.", ["p-cyber", "t-condense", "l-rail", "f-carre", "d-compact", "c-borde", "b-tonal", "g-ligne", "tb-lignes", "n-souligne", "m-ressort", "e-lueur", "e-crt"]),
    R("Monochrome", "Minimal et SaaS", "Noir et blanc, typographie seule.", ["p-mono", "t-geist", "l-topnav", "f-carre", "d-aere", "c-borde", "b-plein", "g-barres", "tb-lignes", "n-souligne", "m-subtil"]),
    R("Pastel kawaii", "Ludique et coloré", "Barbe à papa, coins ronds, rebonds.", ["p-kawaii", "t-rond", "l-bento", "f-galet", "d-normal", "c-eleve", "b-tonal", "g-anneau", "tb-cartes", "n-pilules", "m-ressort"]),
    R("Forêt nocturne", "Nature et artisanal", "Vert sapin, ambre, très calme la nuit.", ["p-foret", "t-editorial", "l-sidebar", "f-rond", "d-normal", "c-plat", "b-tonal", "g-aire", "tb-lignes", "n-segment", "m-subtil", "e-grain"]),
    R("Désert", "Culture et voyage", "Sable, ocre et bleu de Fès.", ["p-sable", "t-display", "l-split", "f-rond", "d-aere", "c-eleve", "b-plein", "g-aire", "tb-lignes", "n-pilules", "m-cascade"]),
]

PRESETS = [
    {"name": "SaaS sobre", "bricks": ["radix", "t-inter", "l-sidebar", "f-doux", "d-normal", "c-borde", "b-plein", "g-barres", "tb-lignes", "n-souligne", "m-subtil"]},
    {"name": "Nuit développeur", "bricks": ["tokyo", "t-geist", "l-rail", "f-doux", "d-compact", "c-borde", "b-tonal", "g-ligne", "tb-lignes", "n-segment", "m-subtil", "e-lueur"]},
    {"name": "Néo-brutal", "bricks": ["brutal-pal", "t-system", "l-bento", "f-doux", "d-aere", "c-brutal", "b-brutal", "g-barres", "tb-cartes", "n-pilules", "m-ressort"]},
    {"name": "Verre pastel", "bricks": ["latte", "t-system", "l-bento", "f-galet", "d-normal", "c-verre", "b-tonal", "g-aire", "tb-lignes", "n-segment", "m-cascade", "e-aurore"]},
    {"name": "Rétro 98", "bricks": ["win98", "t-system", "l-topnav", "f-carre", "d-compact", "c-biseau", "b-98", "g-barres", "tb-zebre", "n-souligne", "m-aucun"]},
    {"name": "Arcade 8 bits", "bricks": ["nes", "t-pixel", "l-topnav", "f-carre", "d-normal", "c-brutal", "b-pixel", "g-barres", "tb-zebre", "n-pilules", "m-aucun", "e-crt"]},
    {"name": "Industriel", "bricks": ["carbon", "t-plex", "l-sidebar", "f-carre", "d-compact", "c-plat", "b-plein", "g-barres", "tb-zebre", "n-souligne", "m-subtil", "e-grille"]},
    {"name": "Éditorial chaud", "bricks": ["terre", "t-editorial", "l-split", "f-doux", "d-aere", "c-eleve", "b-lien", "g-ligne", "tb-lignes", "n-souligne", "m-subtil", "e-grain"]},
]


FAM_PRESET = {"SaaS sobre": "Minimal et SaaS", "Nuit développeur": "Tech et développeur", "Néo-brutal": "Brutal et expérimental", "Verre pastel": "Ludique et coloré",
              "Rétro 98": "Rétro et nostalgie", "Arcade 8 bits": "Rétro et nostalgie", "Industriel": "Dashboard pro", "Éditorial chaud": "Éditorial et print"}
DESC_PRESET = {"SaaS sobre": "Le classique propre : Radix, Inter, barre latérale.", "Nuit développeur": "Tokyo Night, Geist, rail d'icônes, lueur.",
               "Néo-brutal": "Pervenche, bordures noires, ombres pleines.", "Verre pastel": "Latte, verre dépoli et aurore.",
               "Rétro 98": "Fenêtres grises biseautées, bureau sarcelle.", "Arcade 8 bits": "Pixels, couleurs NES, balayage CRT.",
               "Industriel": "Carbon, Plex, grille technique.", "Éditorial chaud": "Terre cuite, titres serif, grain."}


TAGS = {'Anti-design': 'brut html web1 lien texte', "Index d'archive": 'papier bibliothèque musée fiche catalogue', 'Bento': 'tuiles apple grille produit', 'Blueprint': 'plan ingénieur architecture technique bleu', 'Broadsheet': 'journal presse papier quotidien colonnes', 'Dieter Rams': 'braun industriel appareil minimal', 'Magazine': 'presse papier éditorial revue mode', 'Ma japonais': 'japon zen washi papier calme vide', 'Memphis': '80s pop géométrique enfant fun', 'Néo-brutalisme': 'brutal gumroad ombre bordure', 'Quiet SaaS': 'linear startup produit sombre calme', 'Risograph': 'impression papier affiche fluo print', 'Solarpunk': 'écologie vert nature durable', 'Suisse international': 'swiss helvetica grille affiche', 'Terminal': 'cli code hacker console vert', 'Wabi-sabi': 'artisanal terre papier céramique imparfait', 'Zellige': 'maroc céramique mosaïque marocain artisanat', 'Zine photocopie': 'collage papier punk fanzine photocopie journal', 'Nord calme': 'scandinave bleu froid', 'Dracula pro': 'dev code violet', 'Mocha cosy': 'café chaleureux pastel', 'Aube rosée': 'papier rose doux', 'Nuit rosée': 'violet nuit', 'Labo Solarized': 'science data recherche', 'GitHub sobre': 'dev code outil', 'Admin Tabler': 'admin back-office crm', 'Carbon sombre': 'ibm industriel entreprise', 'Verre nuit': 'glass verre aurore', 'Fintech luxe': 'banque finance or premium', 'Santé rassurante': 'médical clinique hôpital santé', 'Cyberpunk': 'néon futur jeu gaming', 'Monochrome': 'noir blanc portfolio', 'Pastel kawaii': 'mignon enfant japon rose', 'Forêt nocturne': 'nature vert sombre', 'Désert': 'maroc sable voyage tourisme', 'SaaS sobre': 'startup produit', 'Nuit développeur': 'dev code sombre', 'Néo-brutal': 'brutal ombre', 'Verre pastel': 'glass verre aurore', 'Rétro 98': 'windows vintage 90s', 'Arcade 8 bits': 'jeu pixel retro nintendo', 'Industriel': 'usine ibm technique', 'Éditorial chaud': 'blog papier lecture'}


def main():
    ids = {b["id"] for b in BRICKS}
    assert len(ids) == len(BRICKS), "id en double"
    rep = [dict(p, family=FAM_PRESET[p["name"]], desc=DESC_PRESET[p["name"]]) for p in PRESETS] + REPERTOIRE
    for p in rep:
        assert set(p["bricks"]) <= ids, p
        assert p["family"] in FAMILIES, p
        singles = [BK["cat"] for BK in BRICKS if BK["id"] in p["bricks"] and BK["cat"] != "effets"]
        assert len(singles) == len(set(singles)), ("deux briques de la même catégorie", p["name"])
    for p in rep:
        p["tags"] = TAGS.get(p["name"], "")
    names = [p["name"] for p in rep]
    assert len(names) == len(set(names)), "nom en double"
    out = {"cats": [{"key": k, "name": n, "single": s, "help": h} for k, n, s, h in CATS], "bricks": BRICKS,
           "presets": rep, "families": FAMILIES}
    path = Path(__file__).resolve().parent.parent / "styles" / "bricks.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{len(BRICKS)} briques, {len(rep)} styles complets → {path}")


if __name__ == "__main__":
    main()
