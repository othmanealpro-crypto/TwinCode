import json, sys, pathlib
root = pathlib.Path(sys.argv[1])
RM = "\n@media (prefers-reduced-motion: reduce) { .{c}, .{c} * { transition: none !important; animation: none !important; } }"
B = []
def b(slug, name, cat, desc, css, html=None, label="Enregistrer", avoid=""):
    c = "b-" + slug
    css = css.replace("{c}", c).strip()
    if "transition" in css or "animation" in css:
        css += RM.replace("{c}", c)
    B.append({"slug": slug, "name": name, "cat": cat, "desc": desc, "avoid": avoid,
              "css": css, "html": (html or f'<button class="{c}">{label}</button>').replace("{c}", c)})

base = "font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer;"
# ---------- TYPES
b("primary","Primaire","type","L'action principale de l'écran. Un seul par zone.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #2f5d50; color: #fff; }}
.{{c}}:hover {{ background: #264c41; }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}
.{{c}}:disabled {{ opacity: .5; cursor: default; }}""")
b("secondary","Secondaire","type","Action alternative à côté du primaire. Bordure, fond neutre.",
f""".{{c}} {{ {base} border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; }}
.{{c}}:hover {{ border-color: #1c1b19; }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Annuler")
b("ghost","Fantôme","type","Action discrète dans une barre d'outils ou une liste. Fond seulement au survol.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: transparent; color: #1c1b19; }}
.{{c}}:hover {{ background: rgba(0,0,0,.06); }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Filtrer")
b("link","Texte / lien","type","Action tertiaire dans un paragraphe. Soulignée, jamais seulement colorée.",
""".{c} { font: inherit; padding: 0; border: 0; background: none; color: #2f5d50; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.{c}:hover { text-decoration-thickness: 2px; }
.{c}:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; border-radius: 2px; }""", label="Voir le détail")
b("danger","Destructif","type","Supprimer, révoquer. Rouge, et nomme l'objet : « Supprimer le projet ».",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #b42318; color: #fff; }}
.{{c}}:hover {{ background: #912018; }}
.{{c}}:focus-visible {{ outline: 2px solid #b42318; outline-offset: 2px; }}""", label="Supprimer le projet")
b("icon","Icône seule","type","Action compacte. Toujours un aria-label et une infobulle.",
""".{c} { width: 36px; height: 36px; display: inline-grid; place-items: center; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; cursor: pointer; }
.{c}:hover { border-color: #1c1b19; }
.{c}:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }""",
html='<button class="{c}" aria-label="Rechercher" title="Rechercher"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></button>')
b("split","Bouton scindé","type","Action principale + menu de variantes (« Exporter » / format).",
""".{c} { display: inline-flex; border-radius: 6px; overflow: hidden; }
.{c} button { font: 500 14px/1 system-ui, sans-serif; padding: 10px 14px; border: 0; background: #2f5d50; color: #fff; cursor: pointer; }
.{c} button + button { border-left: 1px solid rgba(255,255,255,.35); padding: 10px 10px; }
.{c} button:hover { background: #264c41; }
.{c} button:focus-visible { outline: 2px solid #1c1b19; outline-offset: -2px; }""",
html='<div class="{c}"><button>Exporter</button><button aria-label="Choisir le format">▾</button></div>')
b("toggle","Bascule","type","Un état on/off visible (gras, favori). aria-pressed obligatoire.",
""".{c} { font: 500 14px/1 system-ui, sans-serif; padding: 9px 14px; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; cursor: pointer; transition: background .15s, color .15s; }
.{c}[aria-pressed="true"] { background: #1c1b19; color: #fbf9f4; border-color: #1c1b19; }
.{c}:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }""",
html='<button class="{c}" aria-pressed="false" onclick="this.setAttribute(\'aria-pressed\', this.getAttribute(\'aria-pressed\')!==\'true\')">Favori</button>')
b("fab","Bouton flottant (FAB)","type","Action principale d'une app mobile, en bas à droite. Une seule par écran.",
""".{c} { width: 56px; height: 56px; border-radius: 16px; border: 0; background: #2f5d50; color: #fff; font-size: 24px; box-shadow: 0 6px 16px rgba(0,0,0,.18); cursor: pointer; transition: transform .15s ease-out, box-shadow .15s; }
.{c}:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(0,0,0,.22); }
.{c}:focus-visible { outline: 2px solid #1c1b19; outline-offset: 3px; }""",
html='<button class="{c}" aria-label="Nouveau message">+</button>')
# ---------- FORMES
b("pill","Pilule","forme","Coins entièrement arrondis. Doux, grand public, apps mobiles.",
f""".{{c}} {{ {base} padding: 10px 20px; border: 0; border-radius: 999px; background: #2f5d50; color: #fff; }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Suivre")
b("square","Carré net","forme","Coins à 0. Style suisse, éditorial, outils sérieux.",
f""".{{c}} {{ {base} border: 1.5px solid #111; border-radius: 0; background: #111; color: #fff; letter-spacing: .02em; }}
.{{c}}:hover {{ background: #fff; color: #111; }}
.{{c}}:focus-visible {{ outline: 2px solid #e30613; outline-offset: 2px; }}""", label="Envoyer")
b("brutal","Néo-brutal","forme","Bordure épaisse et ombre dure décalée. Indé, ludique, assumé.",
""".{c} { font: 700 14px/1 system-ui, sans-serif; padding: 11px 18px; border: 2.5px solid #000; border-radius: 6px; background: #ffd23f; color: #000; box-shadow: 4px 4px 0 #000; cursor: pointer; }
.{c}:focus-visible { outline: 2px solid #000; outline-offset: 4px; }""", label="Commencer")
b("bevel","Coin coupé","forme","Angle biseauté en clip-path. Technique, jeu, blueprint.",
f""".{{c}} {{ {base} border: 0; background: #0f3460; color: #e6f0ff; clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px); font-family: ui-monospace, Menlo, monospace; text-transform: uppercase; letter-spacing: .06em; font-size: 12px; }}
.{{c}}:focus-visible {{ outline: 2px solid #ffd166; outline-offset: 2px; }}""", label="Déployer")
b("circle","Cercle","forme","Icône seule ronde : lecture, micro, ajout.",
""".{c} { width: 44px; height: 44px; border-radius: 50%; border: 0; background: #1c1b19; color: #fff; display: inline-grid; place-items: center; cursor: pointer; }
.{c}:focus-visible { outline: 2px solid #2f5d50; outline-offset: 3px; }""",
html='<button class="{c}" aria-label="Lire"><svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></button>')
b("organic","Organique","forme","Coins irréguliers (border-radius à 8 valeurs). Solarpunk, wabi-sabi, artisanal.",
f""".{{c}} {{ {base} padding: 11px 20px; border: 0; border-radius: 18px 8px 16px 10px / 10px 16px 8px 18px; background: #4f7942; color: #fff; }}
.{{c}}:focus-visible {{ outline: 2px solid #4f7942; outline-offset: 3px; }}""", label="Planter")
b("stamp","Tampon","forme","Bordure double, petites capitales. Zine, archive, risographie.",
""".{c} { font: 600 12px/1 ui-monospace, Menlo, monospace; letter-spacing: .12em; text-transform: uppercase; padding: 10px 14px; border: 3px double #9b2c2c; border-radius: 3px; background: transparent; color: #9b2c2c; transform: rotate(-1.5deg); cursor: pointer; }
.{c}:focus-visible { outline: 2px solid #9b2c2c; outline-offset: 3px; }""", label="Approuvé")
# ---------- ANIMATIONS
b("press","Pression","animation","Le bouton s'enfonce légèrement au clic. La base, à mettre partout.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #2f5d50; color: #fff; transition: transform .08s ease-out; }}
.{{c}}:active {{ transform: scale(.97); }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Clique-moi")
b("lift","Soulèvement","animation","Monte de 2px et l'ombre grandit au survol. Cartes, CTA de landing.",
f""".{{c}} {{ {base} border: 1px solid #cfc8b8; border-radius: 8px; background: #fbf9f4; color: #1c1b19; box-shadow: 0 1px 2px rgba(0,0,0,.06); transition: transform .15s ease-out, box-shadow .15s ease-out; }}
.{{c}}:hover {{ transform: translateY(-2px); box-shadow: 0 6px 14px rgba(0,0,0,.1); }}
.{{c}}:active {{ transform: translateY(0); }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Découvrir")
b("brutal-press","Ombre qui s'écrase","animation","Néo-brutal : au clic, le bouton rejoint son ombre.",
""".{c} { font: 700 14px/1 system-ui, sans-serif; padding: 11px 18px; border: 2.5px solid #000; border-radius: 6px; background: #7df9ff; color: #000; box-shadow: 4px 4px 0 #000; cursor: pointer; transition: transform .08s, box-shadow .08s; }
.{c}:hover { transform: translate(-1px,-1px); box-shadow: 5px 5px 0 #000; }
.{c}:active { transform: translate(4px,4px); box-shadow: 0 0 0 #000; }
.{c}:focus-visible { outline: 2px solid #000; outline-offset: 4px; }""", label="Appuie")
b("fill","Remplissage glissant","animation","La couleur remplit le bouton de gauche à droite au survol.",
f""".{{c}} {{ {base} border: 1.5px solid #1c1b19; border-radius: 6px; color: #1c1b19; background: linear-gradient(#1c1b19 0 0) no-repeat left / 0% 100%; transition: background-size .25s ease-out, color .25s; }}
.{{c}}:hover {{ background-size: 100% 100%; color: #fbf9f4; }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""", label="Voir le projet")
b("underline","Soulignement qui pousse","animation","Un trait se dessine sous le texte. Liens de navigation, éditorial.",
""".{c} { font: 500 15px/1.4 system-ui, sans-serif; padding: 4px 0; border: 0; color: #1c1b19; cursor: pointer; background: linear-gradient(currentColor 0 0) no-repeat left bottom / 0% 2px; transition: background-size .25s ease-out; }
.{c}:hover, .{c}:focus-visible { background-size: 100% 2px; outline: none; }""", label="Lire l'article")
b("arrow","Flèche qui avance","animation","La flèche glisse de quelques pixels : « suivant », « en savoir plus ».",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #2f5d50; color: #fff; display: inline-flex; gap: 8px; align-items: center; }}
.{{c}} span {{ transition: transform .18s ease-out; }}
.{{c}}:hover span {{ transform: translateX(4px); }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""",
html='<button class="{c}">Continuer <span aria-hidden="true">→</span></button>')
b("loading","Chargement intégré","animation","Le libellé laisse place à un spinner pendant la requête ; la largeur ne bouge pas.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #2f5d50; color: #fff; position: relative; }}
.{{c}}[aria-busy="true"] {{ color: transparent; pointer-events: none; }}
.{{c}}[aria-busy="true"]::after {{ content: ""; position: absolute; inset: 0; margin: auto; width: 16px; height: 16px; border: 2px solid #fff; border-right-color: transparent; border-radius: 50%; animation: {{c}}-spin .7s linear infinite; }}
@keyframes {{c}}-spin {{ to {{ transform: rotate(360deg); }} }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""",
html='<button class="{c}" onclick="this.setAttribute(\'aria-busy\',\'true\');setTimeout(()=>this.removeAttribute(\'aria-busy\'),1500)">Publier</button>')
b("success","Succès","animation","Après l'action, le bouton confirme (« Enregistré ✓ ») puis revient.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #2f5d50; color: #fff; transition: background .2s; }}
.{{c}}.ok {{ background: #15803d; }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""",
html='<button class="{c}" onclick="const t=this.textContent;this.classList.add(\'ok\');this.textContent=\'Enregistré ✓\';setTimeout(()=>{{this.classList.remove(\'ok\');this.textContent=t}},1400)">Enregistrer</button>')
b("ripple","Onde (Material)","animation","Une onde part du point de clic. Android, Material. À doser.",
f""".{{c}} {{ {base} border: 0; border-radius: 6px; background: #30638e; color: #fff; position: relative; overflow: hidden; }}
.{{c}} .wave {{ position: absolute; border-radius: 50%; background: rgba(255,255,255,.45); transform: scale(0); animation: {{c}}-w .5s ease-out forwards; pointer-events: none; }}
@keyframes {{c}}-w {{ to {{ transform: scale(4); opacity: 0; }} }}
.{{c}}:focus-visible {{ outline: 2px solid #30638e; outline-offset: 2px; }}""",
html='<button class="{c}" onclick="const r=this.getBoundingClientRect(),s=Math.max(r.width,r.height),w=document.createElement(\'span\');w.className=\'wave\';w.style.cssText=`width:${{s}}px;height:${{s}}px;left:${{event.clientX-r.left-s/2}}px;top:${{event.clientY-r.top-s/2}}px`;this.append(w);setTimeout(()=>w.remove(),500)">Valider</button>',
avoid="Pas sur un site éditorial ou suisse : c'est une signature Android.")
b("shake","Secousse d'erreur","animation","Le bouton tremble quand l'action échoue. Toujours avec un message d'erreur à côté.",
f""".{{c}} {{ {base} border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; }}
.{{c}}.err {{ animation: {{c}}-s .35s; border-color: #b42318; color: #b42318; }}
@keyframes {{c}}-s {{ 20%,60% {{ transform: translateX(-4px); }} 40%,80% {{ transform: translateX(4px); }} }}
.{{c}}:focus-visible {{ outline: 2px solid #2f5d50; outline-offset: 2px; }}""",
html='<button class="{c}" onclick="this.classList.remove(\'err\');void this.offsetWidth;this.classList.add(\'err\')">Se connecter</button>')
b("glow","Halo pulsé","animation","Un halo respire autour du bouton. Seulement pour attirer vers UNE action rare (première utilisation).",
f""".{{c}} {{ {base} border: 0; border-radius: 999px; background: #e76f51; color: #fff; animation: {{c}}-p 2.4s ease-in-out infinite; }}
@keyframes {{c}}-p {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(231,111,81,.45); }} 50% {{ box-shadow: 0 0 0 8px rgba(231,111,81,0); }} }}
.{{c}}:focus-visible {{ outline: 2px solid #e76f51; outline-offset: 3px; }}""", label="Essayer",
avoid="Jamais plusieurs à l'écran, jamais en permanence dans une app : ça fatigue.")

(root / "styles" / "buttons.json").write_text(json.dumps(B, ensure_ascii=False, indent=1))
md = ["# Boutons : types, formes et animations", "",
      "Galerie utilisée par l'onglet Styles de `twincode serve`. Chaque bouton est autonome (une classe `b-<slug>`),",
      "accessible (focus visible, aria quand il faut) et respecte `prefers-reduced-motion`.", "",
      "Règles : un seul bouton primaire par zone ; un libellé qui commence par un verbe ; une animation",
      "explique un changement (pression, chargement, succès, erreur) et ne décore pas.", ""]
for cat, title in (("type", "Types"), ("forme", "Formes"), ("animation", "Animations")):
    md += [f"## {title}", ""]
    for x in B:
        if x["cat"] != cat:
            continue
        md += [f"### {x['name']} (`b-{x['slug']}`)", "", x["desc"] + (f" **À éviter :** {x['avoid']}" if x["avoid"] else ""), "",
               "```html", x["html"], "```", "", "```css", x["css"], "```", ""]
(root / "styles" / "boutons.md").write_text("\n".join(md))
print(len(B), "boutons")
