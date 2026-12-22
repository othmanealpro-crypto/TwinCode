# Boutons : types, formes et animations

Galerie utilisée par l'onglet Styles de `twincode serve`. Chaque bouton est autonome (une classe `b-<slug>`),
accessible (focus visible, aria quand il faut) et respecte `prefers-reduced-motion`.

Règles : un seul bouton primaire par zone ; un libellé qui commence par un verbe ; une animation
explique un changement (pression, chargement, succès, erreur) et ne décore pas.

## Types

### Primaire (`b-primary`)

L'action principale de l'écran. Un seul par zone.

```html
<button class="b-primary">Enregistrer</button>
```

```css
.b-primary { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #2f5d50; color: #fff; }
.b-primary:hover { background: #264c41; }
.b-primary:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
.b-primary:disabled { opacity: .5; cursor: default; }
```

### Secondaire (`b-secondary`)

Action alternative à côté du primaire. Bordure, fond neutre.

```html
<button class="b-secondary">Annuler</button>
```

```css
.b-secondary { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; }
.b-secondary:hover { border-color: #1c1b19; }
.b-secondary:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
```

### Fantôme (`b-ghost`)

Action discrète dans une barre d'outils ou une liste. Fond seulement au survol.

```html
<button class="b-ghost">Filtrer</button>
```

```css
.b-ghost { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: transparent; color: #1c1b19; }
.b-ghost:hover { background: rgba(0,0,0,.06); }
.b-ghost:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
```

### Texte / lien (`b-link`)

Action tertiaire dans un paragraphe. Soulignée, jamais seulement colorée.

```html
<button class="b-link">Voir le détail</button>
```

```css
.b-link { font: inherit; padding: 0; border: 0; background: none; color: #2f5d50; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.b-link:hover { text-decoration-thickness: 2px; }
.b-link:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; border-radius: 2px; }
```

### Destructif (`b-danger`)

Supprimer, révoquer. Rouge, et nomme l'objet : « Supprimer le projet ».

```html
<button class="b-danger">Supprimer le projet</button>
```

```css
.b-danger { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #b42318; color: #fff; }
.b-danger:hover { background: #912018; }
.b-danger:focus-visible { outline: 2px solid #b42318; outline-offset: 2px; }
```

### Icône seule (`b-icon`)

Action compacte. Toujours un aria-label et une infobulle.

```html
<button class="b-icon" aria-label="Rechercher" title="Rechercher"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></button>
```

```css
.b-icon { width: 36px; height: 36px; display: inline-grid; place-items: center; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; cursor: pointer; }
.b-icon:hover { border-color: #1c1b19; }
.b-icon:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
```

### Bouton scindé (`b-split`)

Action principale + menu de variantes (« Exporter » / format).

```html
<div class="b-split"><button>Exporter</button><button aria-label="Choisir le format">▾</button></div>
```

```css
.b-split { display: inline-flex; border-radius: 6px; overflow: hidden; }
.b-split button { font: 500 14px/1 system-ui, sans-serif; padding: 10px 14px; border: 0; background: #2f5d50; color: #fff; cursor: pointer; }
.b-split button + button { border-left: 1px solid rgba(255,255,255,.35); padding: 10px 10px; }
.b-split button:hover { background: #264c41; }
.b-split button:focus-visible { outline: 2px solid #1c1b19; outline-offset: -2px; }
```

### Bascule (`b-toggle`)

Un état on/off visible (gras, favori). aria-pressed obligatoire.

```html
<button class="b-toggle" aria-pressed="false" onclick="this.setAttribute('aria-pressed', this.getAttribute('aria-pressed')!=='true')">Favori</button>
```

```css
.b-toggle { font: 500 14px/1 system-ui, sans-serif; padding: 9px 14px; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; cursor: pointer; transition: background .15s, color .15s; }
.b-toggle[aria-pressed="true"] { background: #1c1b19; color: #fbf9f4; border-color: #1c1b19; }
.b-toggle:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-toggle, .b-toggle * { transition: none !important; animation: none !important; } }
```

### Bouton flottant (FAB) (`b-fab`)

Action principale d'une app mobile, en bas à droite. Une seule par écran.

```html
<button class="b-fab" aria-label="Nouveau message">+</button>
```

```css
.b-fab { width: 56px; height: 56px; border-radius: 16px; border: 0; background: #2f5d50; color: #fff; font-size: 24px; box-shadow: 0 6px 16px rgba(0,0,0,.18); cursor: pointer; transition: transform .15s ease-out, box-shadow .15s; }
.b-fab:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(0,0,0,.22); }
.b-fab:focus-visible { outline: 2px solid #1c1b19; outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .b-fab, .b-fab * { transition: none !important; animation: none !important; } }
```

## Formes

### Pilule (`b-pill`)

Coins entièrement arrondis. Doux, grand public, apps mobiles.

```html
<button class="b-pill">Suivre</button>
```

```css
.b-pill { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; padding: 10px 20px; border: 0; border-radius: 999px; background: #2f5d50; color: #fff; }
.b-pill:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
```

### Carré net (`b-square`)

Coins à 0. Style suisse, éditorial, outils sérieux.

```html
<button class="b-square">Envoyer</button>
```

```css
.b-square { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 1.5px solid #111; border-radius: 0; background: #111; color: #fff; letter-spacing: .02em; }
.b-square:hover { background: #fff; color: #111; }
.b-square:focus-visible { outline: 2px solid #e30613; outline-offset: 2px; }
```

### Néo-brutal (`b-brutal`)

Bordure épaisse et ombre dure décalée. Indé, ludique, assumé.

```html
<button class="b-brutal">Commencer</button>
```

```css
.b-brutal { font: 700 14px/1 system-ui, sans-serif; padding: 11px 18px; border: 2.5px solid #000; border-radius: 6px; background: #ffd23f; color: #000; box-shadow: 4px 4px 0 #000; cursor: pointer; }
.b-brutal:focus-visible { outline: 2px solid #000; outline-offset: 4px; }
```

### Coin coupé (`b-bevel`)

Angle biseauté en clip-path. Technique, jeu, blueprint.

```html
<button class="b-bevel">Déployer</button>
```

```css
.b-bevel { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; background: #0f3460; color: #e6f0ff; clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px); font-family: ui-monospace, Menlo, monospace; text-transform: uppercase; letter-spacing: .06em; font-size: 12px; }
.b-bevel:focus-visible { outline: 2px solid #ffd166; outline-offset: 2px; }
```

### Cercle (`b-circle`)

Icône seule ronde : lecture, micro, ajout.

```html
<button class="b-circle" aria-label="Lire"><svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></button>
```

```css
.b-circle { width: 44px; height: 44px; border-radius: 50%; border: 0; background: #1c1b19; color: #fff; display: inline-grid; place-items: center; cursor: pointer; }
.b-circle:focus-visible { outline: 2px solid #2f5d50; outline-offset: 3px; }
```

### Organique (`b-organic`)

Coins irréguliers (border-radius à 8 valeurs). Solarpunk, wabi-sabi, artisanal.

```html
<button class="b-organic">Planter</button>
```

```css
.b-organic { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; padding: 11px 20px; border: 0; border-radius: 18px 8px 16px 10px / 10px 16px 8px 18px; background: #4f7942; color: #fff; }
.b-organic:focus-visible { outline: 2px solid #4f7942; outline-offset: 3px; }
```

### Tampon (`b-stamp`)

Bordure double, petites capitales. Zine, archive, risographie.

```html
<button class="b-stamp">Approuvé</button>
```

```css
.b-stamp { font: 600 12px/1 ui-monospace, Menlo, monospace; letter-spacing: .12em; text-transform: uppercase; padding: 10px 14px; border: 3px double #9b2c2c; border-radius: 3px; background: transparent; color: #9b2c2c; transform: rotate(-1.5deg); cursor: pointer; }
.b-stamp:focus-visible { outline: 2px solid #9b2c2c; outline-offset: 3px; }
```

## Animations

### Pression (`b-press`)

Le bouton s'enfonce légèrement au clic. La base, à mettre partout.

```html
<button class="b-press">Clique-moi</button>
```

```css
.b-press { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #2f5d50; color: #fff; transition: transform .08s ease-out; }
.b-press:active { transform: scale(.97); }
.b-press:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-press, .b-press * { transition: none !important; animation: none !important; } }
```

### Soulèvement (`b-lift`)

Monte de 2px et l'ombre grandit au survol. Cartes, CTA de landing.

```html
<button class="b-lift">Découvrir</button>
```

```css
.b-lift { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 1px solid #cfc8b8; border-radius: 8px; background: #fbf9f4; color: #1c1b19; box-shadow: 0 1px 2px rgba(0,0,0,.06); transition: transform .15s ease-out, box-shadow .15s ease-out; }
.b-lift:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(0,0,0,.1); }
.b-lift:active { transform: translateY(0); }
.b-lift:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-lift, .b-lift * { transition: none !important; animation: none !important; } }
```

### Ombre qui s'écrase (`b-brutal-press`)

Néo-brutal : au clic, le bouton rejoint son ombre.

```html
<button class="b-brutal-press">Appuie</button>
```

```css
.b-brutal-press { font: 700 14px/1 system-ui, sans-serif; padding: 11px 18px; border: 2.5px solid #000; border-radius: 6px; background: #7df9ff; color: #000; box-shadow: 4px 4px 0 #000; cursor: pointer; transition: transform .08s, box-shadow .08s; }
.b-brutal-press:hover { transform: translate(-1px,-1px); box-shadow: 5px 5px 0 #000; }
.b-brutal-press:active { transform: translate(4px,4px); box-shadow: 0 0 0 #000; }
.b-brutal-press:focus-visible { outline: 2px solid #000; outline-offset: 4px; }
@media (prefers-reduced-motion: reduce) { .b-brutal-press, .b-brutal-press * { transition: none !important; animation: none !important; } }
```

### Remplissage glissant (`b-fill`)

La couleur remplit le bouton de gauche à droite au survol.

```html
<button class="b-fill">Voir le projet</button>
```

```css
.b-fill { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 1.5px solid #1c1b19; border-radius: 6px; color: #1c1b19; background: linear-gradient(#1c1b19 0 0) no-repeat left / 0% 100%; transition: background-size .25s ease-out, color .25s; }
.b-fill:hover { background-size: 100% 100%; color: #fbf9f4; }
.b-fill:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-fill, .b-fill * { transition: none !important; animation: none !important; } }
```

### Soulignement qui pousse (`b-underline`)

Un trait se dessine sous le texte. Liens de navigation, éditorial.

```html
<button class="b-underline">Lire l'article</button>
```

```css
.b-underline { font: 500 15px/1.4 system-ui, sans-serif; padding: 4px 0; border: 0; color: #1c1b19; cursor: pointer; background: linear-gradient(currentColor 0 0) no-repeat left bottom / 0% 2px; transition: background-size .25s ease-out; }
.b-underline:hover, .b-underline:focus-visible { background-size: 100% 2px; outline: none; }
@media (prefers-reduced-motion: reduce) { .b-underline, .b-underline * { transition: none !important; animation: none !important; } }
```

### Flèche qui avance (`b-arrow`)

La flèche glisse de quelques pixels : « suivant », « en savoir plus ».

```html
<button class="b-arrow">Continuer <span aria-hidden="true">→</span></button>
```

```css
.b-arrow { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #2f5d50; color: #fff; display: inline-flex; gap: 8px; align-items: center; }
.b-arrow span { transition: transform .18s ease-out; }
.b-arrow:hover span { transform: translateX(4px); }
.b-arrow:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-arrow, .b-arrow * { transition: none !important; animation: none !important; } }
```

### Chargement intégré (`b-loading`)

Le libellé laisse place à un spinner pendant la requête ; la largeur ne bouge pas.

```html
<button class="b-loading" onclick="this.setAttribute('aria-busy','true');setTimeout(()=>this.removeAttribute('aria-busy'),1500)">Publier</button>
```

```css
.b-loading { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #2f5d50; color: #fff; position: relative; }
.b-loading[aria-busy="true"] { color: transparent; pointer-events: none; }
.b-loading[aria-busy="true"]::after { content: ""; position: absolute; inset: 0; margin: auto; width: 16px; height: 16px; border: 2px solid #fff; border-right-color: transparent; border-radius: 50%; animation: b-loading-spin .7s linear infinite; }
@keyframes b-loading-spin { to { transform: rotate(360deg); } }
.b-loading:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-loading, .b-loading * { transition: none !important; animation: none !important; } }
```

### Succès (`b-success`)

Après l'action, le bouton confirme (« Enregistré ✓ ») puis revient.

```html
<button class="b-success" onclick="const t=this.textContent;this.classList.add('ok');this.textContent='Enregistré ✓';setTimeout(()=>{{this.classList.remove('ok');this.textContent=t}},1400)">Enregistrer</button>
```

```css
.b-success { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #2f5d50; color: #fff; transition: background .2s; }
.b-success.ok { background: #15803d; }
.b-success:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-success, .b-success * { transition: none !important; animation: none !important; } }
```

### Onde (Material) (`b-ripple`)

Une onde part du point de clic. Android, Material. À doser. **À éviter :** Pas sur un site éditorial ou suisse : c'est une signature Android.

```html
<button class="b-ripple" onclick="const r=this.getBoundingClientRect(),s=Math.max(r.width,r.height),w=document.createElement('span');w.className='wave';w.style.cssText=`width:${{s}}px;height:${{s}}px;left:${{event.clientX-r.left-s/2}}px;top:${{event.clientY-r.top-s/2}}px`;this.append(w);setTimeout(()=>w.remove(),500)">Valider</button>
```

```css
.b-ripple { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 6px; background: #30638e; color: #fff; position: relative; overflow: hidden; }
.b-ripple .wave { position: absolute; border-radius: 50%; background: rgba(255,255,255,.45); transform: scale(0); animation: b-ripple-w .5s ease-out forwards; pointer-events: none; }
@keyframes b-ripple-w { to { transform: scale(4); opacity: 0; } }
.b-ripple:focus-visible { outline: 2px solid #30638e; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-ripple, .b-ripple * { transition: none !important; animation: none !important; } }
```

### Secousse d'erreur (`b-shake`)

Le bouton tremble quand l'action échoue. Toujours avec un message d'erreur à côté.

```html
<button class="b-shake" onclick="this.classList.remove('err');void this.offsetWidth;this.classList.add('err')">Se connecter</button>
```

```css
.b-shake { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 1px solid #cfc8b8; border-radius: 6px; background: #fbf9f4; color: #1c1b19; }
.b-shake.err { animation: b-shake-s .35s; border-color: #b42318; color: #b42318; }
@keyframes b-shake-s { 20%,60% { transform: translateX(-4px); } 40%,80% { transform: translateX(4px); } }
.b-shake:focus-visible { outline: 2px solid #2f5d50; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .b-shake, .b-shake * { transition: none !important; animation: none !important; } }
```

### Halo pulsé (`b-glow`)

Un halo respire autour du bouton. Seulement pour attirer vers UNE action rare (première utilisation). **À éviter :** Jamais plusieurs à l'écran, jamais en permanence dans une app : ça fatigue.

```html
<button class="b-glow">Essayer</button>
```

```css
.b-glow { font: 500 14px/1 system-ui, sans-serif; padding: 10px 16px; cursor: pointer; border: 0; border-radius: 999px; background: #e76f51; color: #fff; animation: b-glow-p 2.4s ease-in-out infinite; }
@keyframes b-glow-p { 0%,100% { box-shadow: 0 0 0 0 rgba(231,111,81,.45); } 50% { box-shadow: 0 0 0 8px rgba(231,111,81,0); } }
.b-glow:focus-visible { outline: 2px solid #e76f51; outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .b-glow, .b-glow * { transition: none !important; animation: none !important; } }
```
