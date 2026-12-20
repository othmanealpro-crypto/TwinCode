"""Interface unique : une application qui réunit projets, graphe, circuits, recherche,
rapport et styles. `nexus app` écrit reports/app.html ; `nexus serve` la sert en local
avec la recherche neuronale (/api/search)."""
from __future__ import annotations

import json
import platform
import re
import shlex
import shutil
import subprocess
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .index import Index


def _styles(root: Path) -> list[dict]:
    out = []
    for f in sorted((root / "styles").glob("*.md")):
        if f.name in ("README.md", "INDEX.md", "boutons.md"):
            continue
        txt = f.read_text()
        parts = txt.split("---", 2)
        meta = {}
        if len(parts) == 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
        colors = re.findall(r"--[\w-]+:\s*(#[0-9a-fA-F]{3,8})", txt)
        out.append({"slug": f.stem, "name": meta.get("name", f.stem), "niche": meta.get("niche", ""),
                    "summary": meta.get("summary", ""), "keywords": meta.get("keywords", ""),
                    "colors": colors[:6], "md": parts[2] if len(parts) == 3 else txt})
    return out


# boutons conseillés pour chaque style du répertoire
STYLE_BUTTONS = {
    "swiss-international": ["square", "underline", "press"], "neo-brutalism": ["brutal", "brutal-press", "shake"],
    "editorial-magazine": ["link", "underline", "arrow"], "bento-grid": ["primary", "lift", "icon"],
    "japanese-ma": ["link", "underline", "ghost"], "terminal-cli": ["square", "loading", "ghost"],
    "risograph": ["stamp", "brutal-press", "fill"], "dieter-rams": ["circle", "press", "toggle"],
    "solarpunk": ["organic", "lift", "success"], "zellige-moroccan": ["bevel", "fill", "arrow"],
    "broadsheet-newspaper": ["link", "square", "underline"], "blueprint-technical": ["bevel", "loading", "split"],
    "zine-photocopy": ["stamp", "shake", "brutal"], "quiet-saas": ["primary", "secondary", "ghost", "split", "loading"],
    "anti-design": ["link", "square"], "memphis": ["pill", "brutal-press", "glow"],
    "wabi-sabi": ["organic", "underline", "lift"], "archival-index": ["square", "toggle", "link"],
}


def collect(root: Path, ix: Index) -> dict:
    syms = [{"i": i, "n": s["qualname"], "p": s["project"], "f": s["file"], "l": s["start"],
             "k": s["kind"], "g": s["signature"][:160], "d": s["doc"][:160],
             "lg": s["lang"], "ln": s["lines"], "dc": 1 if s["doc"] else 0}
            for i, s in enumerate(ix.symbols) if not s.get("reference")]
    from collections import Counter
    S = ix.symbols
    pairs = Counter(tuple(sorted((S[a]["project"], S[b]["project"]))) for a, b, _ in ix.edges["semantic"]
                    if S[a]["project"] != S[b]["project"] and not (S[a].get("reference") or S[b].get("reference")))
    circuits = sorted(p.stem for p in (root / "reports" / "circuits").glob("*.html"))
    report = (root / "reports" / "latest.md").read_text() if (root / "reports" / "latest.md").exists() else ""
    bfile = root / "styles" / "buttons.json"
    buttons = json.loads(bfile.read_text()) if bfile.exists() else []
    guide = (root / "styles" / "README.md").read_text() if (root / "styles" / "README.md").exists() else ""
    from .report import candidates
    return {"improvements": candidates(ix), "pairs": [[a, b, n] for (a, b), n in pairs.most_common(15)], "symbols": syms, "circuits": circuits, "report": report, "styles": _styles(root),
            "styleGuide": guide, "buttons": buttons, "styleButtons": STYLE_BUTTONS, "meta": ix.meta}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Nexus</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#f1eee6;--ink:#1c1b19;--card:#fbf9f4;--accent:#2f5d50;--line:#cfc8b8;--mute:#6f6a5e;--side:#e8e4d9;--series:#257de0;--series-h:#1b64be}
@media (prefers-color-scheme:dark){:root{--bg:#171614;--ink:#ebe6da;--card:#201f1c;--accent:#7fb8a4;--line:#36332d;--mute:#9a9486;--side:#1c1b19;--series:#338ced;--series-h:#6aabf1}}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 ui-serif,Georgia,serif;display:grid;grid-template-columns:220px 1fr}
.mono,nav,.meta,input,select,code,pre,td,th{font-family:ui-monospace,"SF Mono",Menlo,monospace}
aside{background:var(--side);border-right:1px solid var(--line);padding:22px 14px;display:flex;flex-direction:column;gap:20px}
.brand{font:600 22px/1 ui-serif,Georgia,serif;letter-spacing:-.02em;padding:0 8px}.brand small{display:block;font:11px ui-monospace,Menlo,monospace;color:var(--mute);margin-top:6px;letter-spacing:0}
nav{display:flex;flex-direction:column;gap:2px;font-size:13px}
nav button{all:unset;cursor:pointer;padding:8px 10px;border-radius:5px;display:flex;justify-content:space-between;color:var(--ink)}
nav button:hover{background:var(--card)}nav button[aria-current=page]{background:var(--card);box-shadow:inset 2px 0 0 var(--accent)}
nav kbd{font-size:11px;color:var(--mute)}nav button:focus-visible{outline:2px solid var(--accent)}
.foot{margin-top:auto;font-size:11px;color:var(--mute);padding:0 8px;font-family:ui-monospace,Menlo,monospace}
main{min-width:0;height:100vh;overflow:hidden;display:flex;flex-direction:column}
section{display:none;flex:1;min-height:0}section.on{display:flex;flex-direction:column}
iframe{border:0;flex:1;width:100%;background:var(--bg)}
.pad{padding:28px 32px;overflow:auto;flex:1}
.bar{display:flex;gap:10px;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);flex-wrap:wrap}
input,select{font-size:13px;padding:8px 10px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:5px}
input:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
#q{flex:1;min-width:240px;font-size:15px;padding:10px 12px}
.res{border-bottom:1px solid var(--line);padding:10px 0}.res b{font-weight:600}.res .meta{font-size:12px;color:var(--mute)}.res code{font-size:12px;color:var(--mute);display:block;white-space:pre-wrap;word-break:break-word}
.score{font:12px ui-monospace,Menlo,monospace;color:var(--accent);margin-right:8px}
.md{max-width:900px}.md h1{font-size:30px;margin:0 0 12px}.md h2{font-size:20px;margin:28px 0 8px;border-top:1px solid var(--line);padding-top:16px}
.md table{border-collapse:collapse;font-size:12px}.md td,.md th{border:1px solid var(--line);padding:5px 8px}.md code{background:var(--card);padding:1px 4px;border-radius:3px;font-size:.88em}
.md pre{background:var(--card);border:1px solid var(--line);padding:12px;border-radius:5px;overflow:auto;font-size:12px}.md blockquote{border-left:3px solid var(--accent);margin:0;padding-left:12px;color:var(--mute)}
.styles{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.st{all:unset;cursor:pointer;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px;display:flex;flex-direction:column;gap:8px}
.st:hover{border-color:var(--ink)}.st:focus-visible{outline:2px solid var(--accent)}
.sw{display:flex;height:26px;border-radius:4px;overflow:hidden;border:1px solid var(--line)}.sw i{flex:1}
.st h3{margin:0;font-size:17px}.st p{margin:0;font-size:13px}.tag{font:11px ui-monospace,Menlo,monospace;color:var(--mute)}
.back{all:unset;cursor:pointer;font:13px ui-monospace,Menlo,monospace;color:var(--accent);margin-bottom:12px;display:inline-block}
.charts{display:grid;grid-template-columns:repeat(auto-fill,minmax(460px,1fr));gap:18px}
.chart{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:16px 18px}
.chart h3{margin:0;font-size:16px}.chart .sub{margin:2px 0 10px;font-size:12px;color:var(--mute);font-family:ui-monospace,Menlo,monospace}
.chart svg{display:block;width:100%;height:auto;overflow:visible}.chart text{font:11px ui-monospace,Menlo,monospace;fill:var(--mute)}
.chart text.v{fill:var(--ink)}.chart .bar{fill:var(--series)}.chart .hit{fill:transparent}.chart .hit:hover+.bar,.chart g:hover .bar{fill:var(--series-h)}
.chart .grid{stroke:var(--line);stroke-width:1}
.tbtn{all:unset;cursor:pointer;font:12px ui-monospace,Menlo,monospace;color:var(--accent);margin-top:8px}.tbtn:focus-visible{outline:2px solid var(--accent)}
.chart table{border-collapse:collapse;font-size:12px;margin-top:8px;width:100%}.chart td,.chart th{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left}.chart td.n{text-align:right;font-variant-numeric:tabular-nums}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--card);font:12px ui-monospace,Menlo,monospace;padding:6px 8px;border-radius:4px;display:none;z-index:9;max-width:320px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:18px}.tiles div{border-top:1px solid var(--ink);padding-top:8px}.tiles b{display:block;font:600 26px/1.1 ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}.tiles span{font:12px ui-monospace,Menlo,monospace;color:var(--mute)}
.imp{border-bottom:1px solid var(--line);padding:12px 0;display:grid;grid-template-columns:1fr auto;gap:4px 16px;align-items:start}
.imp b{font-weight:600}.imp .meta{font-size:12px;color:var(--mute)}.imp.done{opacity:.5}
.kind{font:11px ui-monospace,Menlo,monospace;border:1px solid var(--line);border-radius:3px;padding:0 5px;margin-right:6px;color:var(--mute)}
.acts{display:flex;gap:8px;grid-row:span 2}.acts button{font:12px ui-monospace,Menlo,monospace;padding:6px 10px;border-radius:5px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.acts button.go{background:var(--accent);border-color:var(--accent);color:var(--card)}.acts button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.acts button:disabled{opacity:.5;cursor:default}
.subtabs{display:flex;gap:6px;margin-bottom:18px}.subtabs button{font:13px ui-monospace,Menlo,monospace;padding:7px 12px;border:1px solid var(--line);border-radius:5px;background:var(--card);color:var(--ink);cursor:pointer}
.subtabs button[aria-pressed=true]{background:var(--ink);color:var(--card);border-color:var(--ink)}.subtabs button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.btns{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.bc{background:var(--card);border:1px solid var(--line);border-radius:6px;display:flex;flex-direction:column}
.stage{min-height:110px;display:grid;place-items:center;background:#f6f4ef;border-bottom:1px solid var(--line);border-radius:6px 6px 0 0;padding:18px}
.bc .body{padding:12px 14px;display:flex;flex-direction:column;gap:6px;flex:1}.bc h3{margin:0;font-size:16px}.bc p{margin:0;font-size:13px}.bc .avoid{color:#9b2c2c;font-size:12px}
.bc .row2{display:flex;gap:10px;margin-top:auto;padding-top:6px}
.empty{color:var(--mute);font-size:14px;padding:24px 0}
@media (max-width:760px){body{grid-template-columns:1fr;grid-template-rows:auto 1fr}aside{flex-direction:row;overflow-x:auto;padding:10px;gap:10px}nav{flex-direction:row}.foot,.brand small{display:none}main{height:auto;min-height:80vh}}
</style></head><body>
<aside><div class="brand">Nexus<small id="sub"></small></div>
<nav aria-label="Sections">
<button data-v="projets">Projets <kbd>1</kbd></button><button data-v="graphe">Graphe <kbd>2</kbd></button>
<button data-v="circuits">Circuits <kbd>3</kbd></button><button data-v="recherche">Recherche <kbd>4</kbd></button>
<button data-v="stats">Statistiques <kbd>5</kbd></button><button data-v="ameliorations">Améliorations <kbd>6</kbd></button><button data-v="rapport">Rapport <kbd>7</kbd></button><button data-v="styles">Styles <kbd>8</kbd></button></nav>
<div class="foot" id="mode"></div></aside>
<main>
<section id="v-projets"><iframe title="Tableau de bord des projets" data-src="index.html"></iframe></section>
<section id="v-graphe"><iframe title="Graphe des connexions" data-src="graph.html"></iframe></section>
<section id="v-circuits"><div class="bar"><label class="meta" for="circ">Projet</label><select id="circ"></select></div><iframe id="circframe" title="Circuit du projet"></iframe></section>
<section id="v-recherche"><div class="bar"><input id="q" placeholder="Décris ce que tu cherches : « lire un pdf », « authentification jwt », « sauvegarder un patient »" aria-label="Recherche"><select id="qp" aria-label="Projet"><option value="">Tous les projets</option></select></div><div class="pad" id="results"></div></section>
<section id="v-stats"><div class="pad"><div class="tiles" id="tiles"></div><div class="charts" id="charts"></div></div></section>
<section id="v-ameliorations"><div class="bar"><select id="ip" aria-label="Projet"><option value="">Tous les projets</option></select><select id="ik" aria-label="Type"><option value="">Tous les types</option><option value="doublon">Doublons</option><option value="jumeau">Jumeaux entre projets</option><option value="découper">À découper</option><option value="documenter">À documenter</option></select><label class="meta"><input type="checkbox" id="idone"> afficher les faites</label><button class="tbtn" id="ianalyse">Relancer l'analyse</button></div><div class="pad" id="imp"></div></section>
<section id="v-rapport"><div class="pad"><div class="md" id="report"></div></div></section>
<section id="v-styles"><div class="pad" id="styles"></div></section>
</main><div id="tip" role="tooltip"></div>
<script>
const D=__DATA__;const $=id=>document.getElementById(id);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const projects=[...new Set(D.symbols.map(s=>s.p))].sort();
$('sub').textContent=projects.length+' projets · '+D.symbols.length+' méthodes';
let api=false;
// --- navigation
const views=['projets','graphe','circuits','recherche','stats','ameliorations','rapport','styles'];
function show(v){views.forEach(x=>{$('v-'+x).classList.toggle('on',x===v);document.querySelector('nav [data-v='+x+']').setAttribute('aria-current',x===v?'page':'false')});
 const f=$('v-'+v).querySelector('iframe[data-src]');if(f&&!f.src)f.src=f.dataset.src;
 if(v==='circuits'&&!$('circframe').src)loadCircuit();if(v==='recherche')$('q').focus();history.replaceState(null,'','#'+v)}
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>show(b.dataset.v)));
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,textarea')||e.metaKey||e.ctrlKey||e.altKey)return;const n=+e.key;if(n>=1&&n<=8)show(views[n-1]);if(e.key==='/'){e.preventDefault();show('recherche')}});
// --- circuits
D.circuits.forEach(c=>{const o=el('option',null,c);o.value=c;$('circ').append(o)});
function loadCircuit(){$('circframe').src='circuits/'+encodeURIComponent($('circ').value)+'.html'}
$('circ').addEventListener('change',loadCircuit);
// --- recherche
projects.forEach(p=>{const o=el('option',null,p);o.value=p;$('qp').append(o)});
function words(s){return s.replace(/([a-z])([A-Z])/g,'$1 $2').toLowerCase().split(/[^a-zà-ÿ0-9]+/).filter(w=>w.length>1)}
const IDX=D.symbols.map(s=>new Set(words(s.n+' '+s.f+' '+s.g+' '+s.d)));
function lexical(q,p){const ws=words(q);return D.symbols.map((s,i)=>{if(p&&s.p!==p)return null;let sc=0;ws.forEach(w=>{if(IDX[i].has(w))sc+=1;else if(s.n.toLowerCase().includes(w))sc+=.6});return sc?{s,sc:sc/ws.length}:null}).filter(Boolean).sort((a,b)=>b.sc-a.sc).slice(0,40)}
function render(list,how){const r=$('results');r.replaceChildren();
 if(!list.length){r.append(el('p','empty','Rien trouvé. Essaie d\'autres mots, ou décris ce que fait la fonction.'));return}
 r.append(el('p','meta',list.length+' résultats · '+how));
 list.forEach(({s,sc})=>{const d=el('div','res');const h=el('div');h.append(el('span','score',sc.toFixed(2)),el('b',null,s.n));
  d.append(h,el('div','meta',s.p+' · '+s.f+':'+s.l+' · '+s.k));if(s.g)d.append(el('code',null,s.g));if(s.d)d.append(el('div','meta',s.d));r.append(d)})}
let timer;async function search(){const q=$('q').value.trim(),p=$('qp').value;if(q.length<2){$('results').replaceChildren(el('p','empty','Tape au moins deux lettres. Astuce : touche / pour venir ici.'));return}
 if(api){try{const res=await fetch('/api/search?'+new URLSearchParams({q,project:p,k:30}));if(res.ok){const j=await res.json();render(j.map(x=>({s:x,sc:x.score})),'recherche neuronale');return}}catch(e){}}
 render(lexical(q,p),'recherche par mots (lance « nexus serve » pour la recherche neuronale)')}
$('q').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(search,api?250:80)});$('qp').addEventListener('change',search);
// --- markdown minimal (texte échappé)
function esc(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function inline(s){return esc(s).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>').replace(/\[([^\]]+)\]\(([^)\s]+)\)/g,(m,t,u)=>/^https:\/\//.test(u)?'<a href="'+u+'" rel="noopener">'+t+'</a>':t)}
function md(src){const L=src.split('\n');let h='',i=0;while(i<L.length){const l=L[i];
 if(l.startsWith('```')){let c='';i++;while(i<L.length&&!L[i].startsWith('```'))c+=L[i++]+'\n';h+='<pre>'+esc(c)+'</pre>';i++;continue}
 const m=l.match(/^(#{1,4})\s+(.*)/);if(m){h+='<h'+m[1].length+'>'+inline(m[2])+'</h'+m[1].length+'>';i++;continue}
 if(l.startsWith('|')){let rows=[];while(i<L.length&&L[i].startsWith('|'))rows.push(L[i++]);rows=rows.filter(r=>!/^\|[-| :]+\|$/.test(r));h+='<table>'+rows.map((r,k)=>'<tr>'+r.slice(1,-1).split('|').map(c=>(k?'<td>':'<th>')+inline(c.trim())+(k?'</td>':'</th>')).join('')+'</tr>').join('')+'</table>';continue}
 if(/^\s*[-*] /.test(l)){h+='<ul>';while(i<L.length&&/^\s*[-*] /.test(L[i]))h+='<li>'+inline(L[i++].replace(/^\s*[-*] /,''))+'</li>';h+='</ul>';continue}
 if(/^\d+\. /.test(l)){h+='<ol>';while(i<L.length&&/^\d+\. /.test(L[i]))h+='<li>'+inline(L[i++].replace(/^\d+\. /,''))+'</li>';h+='</ol>';continue}
 if(l.startsWith('>')){h+='<blockquote>'+inline(l.replace(/^>\s?/,''))+'</blockquote>';i++;continue}
 if(l.trim()){let p=[];while(i<L.length&&L[i].trim()&&!/^(#|```|\||\s*[-*] |\d+\. |>)/.test(L[i]))p.push(L[i++]);if(!p.length)p.push(L[i++]);h+='<p>'+inline(p.join(' '))+'</p>';continue}i++}return h}
$('report').innerHTML=md(D.report||'# Pas encore de rapport\n\nLance `nexus report`.');
// --- styles
let sub='styles';
function subtabs(){const t=el('div','subtabs');[['styles','Styles ('+D.styles.length+')'],['boutons','Boutons ('+D.buttons.length+')']].forEach(([k,l])=>{const b=el('button',null,l);b.setAttribute('aria-pressed',k===sub);b.addEventListener('click',()=>{sub=k;k==='styles'?styleList():buttonList()});t.append(b)});return t}
function buttonCard(x){const c=el('div','bc');const st=el('div','stage');const host=el('div');const sh=host.attachShadow({mode:'open'});sh.innerHTML='<style>'+x.css+'</style>'+x.html;st.append(host);
 const b=el('div','body');b.append(el('span','tag',x.cat+' · b-'+x.slug),el('h3',null,x.name),el('p',null,x.desc));if(x.avoid)b.append(el('p','avoid','À éviter : '+x.avoid));
 const r=el('div','row2');[['Copier le CSS',x.css],['Copier le HTML',x.html]].forEach(([l,v])=>{const k=el('button','tbtn',l);k.addEventListener('click',async()=>{await navigator.clipboard.writeText(v);k.textContent='Copié'});r.append(k)});b.append(r);c.append(st,b);return c}
function buttonList(){const w=$('styles');w.replaceChildren(subtabs());const g=el('div','md');g.innerHTML=md('Types, formes et animations de boutons. Chaque aperçu est cliquable. Le CSS copié est autonome, accessible (focus visible) et respecte `prefers-reduced-motion`. Règle d\'or : un seul bouton primaire par zone, un libellé qui commence par un verbe, une animation qui explique un changement.');w.append(g);
 [['type','Types'],['forme','Formes'],['animation','Animations']].forEach(([k,t])=>{w.append(el('h2',null,t));const grid=el('div','btns');D.buttons.filter(x=>x.cat===k).forEach(x=>grid.append(buttonCard(x)));w.append(grid)})}
function styleList(){const w=$('styles');w.replaceChildren(subtabs());const g=el('div','md');g.innerHTML=md(D.styleGuide.split('## Les styles')[0]);w.append(g);
 const grid=el('div','styles');D.styles.forEach(s=>{const b=el('button','st');const sw=el('div','sw');s.colors.forEach(c=>{const i=el('i');i.style.background=c;sw.append(i)});
  b.append(sw,el('h3',null,s.name),el('span','tag',s.niche+' · '+s.keywords),el('p',null,s.summary));b.addEventListener('click',()=>styleOne(s));grid.append(b)});w.append(grid)}
function styleOne(s){const w=$('styles');w.replaceChildren();const back=el('button','back','← Tous les styles');back.addEventListener('click',styleList);const d=el('div','md');d.innerHTML=md(s.md);w.append(back,d);
 const rec=(D.styleButtons[s.slug]||[]).map(k=>D.buttons.find(x=>x.slug===k)).filter(Boolean);if(rec.length){w.append(el('h2',null,'Boutons conseillés pour ce style'));const grid=el('div','btns');rec.forEach(x=>grid.append(buttonCard(x)));w.append(grid)}
 w.scrollTop=0;back.focus()}
styleList();
// --- statistiques (barres horizontales, une seule série : pas de légende)
const tip=$('tip');function tipOn(e,t){tip.textContent=t;tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-330)+'px';tip.style.top=(e.clientY+14)+'px'}function tipOff(){tip.style.display='none'}
const NS='http://www.w3.org/2000/svg';const sv=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
const fmt=n=>n.toLocaleString('fr-FR');
function hbar(title,sub,rows,unit){const c=el('div','chart');c.append(el('h3',null,title),el('p','sub',sub));
 const lw=Math.min(190,8+7*Math.max(...rows.map(r=>r[0].length))),W=460,bh=16,gap=8,H=rows.length*(bh+gap),max=Math.max(...rows.map(r=>r[1]),1),pw=W-lw-56;
 const svg=sv('svg',{viewBox:`0 0 ${W} ${H+4}`,role:'img','aria-label':title});
 [0,.5,1].forEach(f=>svg.append(sv('line',{class:'grid',x1:lw+pw*f,x2:lw+pw*f,y1:0,y2:H})));
 rows.forEach(([lab,v,extra],i)=>{const y=i*(bh+gap),w=Math.max(2,pw*v/max);const g=sv('g',{});
  const t=sv('text',{x:lw-8,y:y+bh/2+4,'text-anchor':'end'});t.textContent=lab.length>26?lab.slice(0,25)+'…':lab;
  const r=Math.min(4,w/2);const path=`M${lw},${y}h${w-r}a${r},${r} 0 0 1 ${r},${r}v${bh-2*r}a${r},${r} 0 0 1 -${r},${r}h-${w-r}z`;
  const b=sv('path',{class:'bar',d:path});const val=sv('text',{class:'v',x:lw+w+6,y:y+bh/2+4});val.textContent=fmt(v)+(unit||'');
  const hit=sv('rect',{class:'hit',x:0,y:y-gap/2,width:W,height:bh+gap});hit.addEventListener('mousemove',e=>tipOn(e,lab+' : '+fmt(v)+(unit||'')+(extra?' · '+extra:'')));hit.addEventListener('mouseleave',tipOff);
  g.append(t,b,val,hit);svg.append(g)});
 c.append(svg);const tb=el('button','tbtn','Voir en tableau');let tab=null;tb.addEventListener('click',()=>{if(tab){tab.remove();tab=null;tb.textContent='Voir en tableau';return}
  tab=el('table');rows.forEach(([l,v,x])=>{const tr=el('tr');tr.append(el('td',null,l),el('td','n',fmt(v)+(unit||'')));if(x)tr.append(el('td',null,x));tab.append(tr)});c.append(tab);tb.textContent='Masquer le tableau'});c.append(tb);return c}
function stats(){const S=D.symbols,F=S.filter(s=>s.k!=='class');const by={};F.forEach(s=>{(by[s.p]=by[s.p]||[]).push(s)});const P=Object.keys(by);
 const tiles=[['projets',P.length],['méthodes',F.length],['lignes de code',F.reduce((a,s)=>a+s.ln,0)],['documentées',Math.round(100*F.filter(s=>s.dc).length/Math.max(1,F.length))+' %'],['plus de 50 lignes',F.filter(s=>s.ln>50).length]];
 $('tiles').replaceChildren(...tiles.map(([l,v])=>{const d=el('div');d.append(el('b',null,typeof v==='number'?fmt(v):v),el('span',null,l));return d}));
 const ch=$('charts');ch.replaceChildren();const top=(o,n)=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,n);
 ch.append(hbar('Méthodes par projet','Les 20 plus gros projets',top(Object.fromEntries(P.map(p=>[p,by[p].length])),20).map(([p,n])=>[p,n,fmt(by[p].reduce((a,s)=>a+s.ln,0))+' lignes'])));
 const lg={};F.forEach(s=>lg[s.lg]=(lg[s.lg]||0)+1);ch.append(hbar('Méthodes par langage','Tous projets confondus',top(lg,10)));
 if(D.pairs.length)ch.append(hbar('Projets qui se ressemblent','Connexions sémantiques entre deux projets',D.pairs.slice(0,12).map(([a,b,n])=>[a+' ↔ '+b,n])));
 const lf={};F.filter(s=>s.ln>50).forEach(s=>lf[s.p]=(lf[s.p]||0)+1);if(Object.keys(lf).length)ch.append(hbar('Fonctions à découper','Fonctions de plus de 50 lignes, par projet',top(lf,15)));
 const doc=P.filter(p=>by[p].length>=10).map(p=>[p,Math.round(100*by[p].filter(s=>s.dc).length/by[p].length),by[p].length+' méthodes']).sort((a,b)=>a[1]-b[1]).slice(0,15);
 if(doc.length)ch.append(hbar('Projets les moins documentés','Part des méthodes avec un commentaire ou une docstring (projets de 10 méthodes ou plus)',doc,' %'));
 const bins=[['1 à 5 lignes',1,5],['6 à 10',6,10],['11 à 20',11,20],['21 à 50',21,50],['51 à 100',51,100],['plus de 100',101,1e9]];
 ch.append(hbar('Taille des fonctions','Nombre de méthodes par tranche de longueur',bins.map(([l,a,b])=>[l,F.filter(s=>s.ln>=a&&s.ln<=b).length])));}
stats();
// --- améliorations : c'est toi qui lances
const DONE=new Set(JSON.parse(localStorage.getItem('nexus-done')||'[]'));const saveDone=()=>localStorage.setItem('nexus-done',JSON.stringify([...DONE]));
[...new Set(D.improvements.map(c=>c.project))].sort().forEach(p=>{const o=el('option',null,p);o.value=p;$('ip').append(o)});
function imps(){const p=$('ip').value,k=$('ik').value,sd=$('idone').checked,w=$('imp');w.replaceChildren();
 const list=D.improvements.filter(c=>(!p||c.project===p)&&(!k||c.kind===k)&&(sd||!DONE.has(c.id)));
 w.append(el('p','meta',list.length+' améliorations possibles. Rien ne se lance tout seul : tu choisis, Claude Code s\'ouvre dans le projet et te montre le diff avant tout commit.'));
 list.slice(0,150).forEach(c=>{const d=el('div','imp'+(DONE.has(c.id)?' done':''));const h=el('div');h.append(el('span','kind',c.kind),el('b',null,c.title));
  const acts=el('div','acts');const go=el('button','go','Lancer');go.title=api?'Ouvre Claude Code dans le dossier du projet':'Lance « nexus serve » pour activer ce bouton';go.disabled=!api;
  go.addEventListener('click',async()=>{go.disabled=true;go.textContent='Ouverture…';try{const r=await fetch('/api/improve',{method:'POST',headers:{'Content-Type':'application/json','X-Nexus':'1'},body:JSON.stringify({id:c.id})});const j=await r.json();go.textContent=j.ok?'Ouvert dans le Terminal':'Échec';if(!j.ok)alert(j.error)}catch(e){go.textContent='Échec'}});
  const cp=el('button',null,'Copier la consigne');cp.addEventListener('click',async()=>{await navigator.clipboard.writeText(c.prompt);cp.textContent='Copiée'});
  const dn=el('button',null,DONE.has(c.id)?'Rouvrir':'Fait');dn.addEventListener('click',()=>{DONE.has(c.id)?DONE.delete(c.id):DONE.add(c.id);saveDone();imps()});
  acts.append(go,cp,dn);d.append(h,acts,el('div','meta',c.project+' · '+c.file+':'+c.line+' · '+c.detail));w.append(d)})}
['ip','ik','idone'].forEach(id=>$(id).addEventListener('change',imps));
$('ianalyse').addEventListener('click',async()=>{if(!api){alert('Lance « nexus serve » pour relancer l\'analyse depuis ici, ou « nexus report » dans un terminal.');return}const b=$('ianalyse');b.textContent='Analyse…';
 try{const r=await fetch('/api/analyse',{method:'POST',headers:{'X-Nexus':'1'}});const j=await r.json();if(j.ok){location.hash='ameliorations';location.reload()}else b.textContent='Échec'}catch(e){b.textContent='Échec'}});
// --- démarrage
fetch('/api/ping').then(r=>{if(r.ok){api=true;$('mode').textContent='Serveur local · recherche neuronale ('+(D.meta.embedder.model||D.meta.embedder.backend)+')'}}).catch(()=>{}).finally(()=>{if(!api)$('mode').textContent='Fichier statique · recherche par mots';imps()});
if(location.hash==='#boutons'){show('styles');sub='boutons';buttonList()}else show(views.includes(location.hash.slice(1))?location.hash.slice(1):'projets');
</script></body></html>"""


def render(root: Path, ix: Index) -> str:
    data = json.dumps(collect(root, ix), ensure_ascii=False).replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", data)


class _Handler(SimpleHTTPRequestHandler):
    ix: Index = None
    lock = threading.Lock()

    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/ping":
            return self._json({"ok": True})
        if u.path == "/api/search":
            q = parse_qs(u.query)
            query = (q.get("q") or [""])[0][:300]
            if len(query) < 2:
                return self._json([])
            k = min(int((q.get("k") or ["20"])[0]), 100)
            proj = (q.get("project") or [""])[0] or None
            with self.lock:
                res = self.ix.search(query, k, project=proj, refs=False)
            S = self.ix.symbols
            return self._json([{"n": S[i]["qualname"], "p": S[i]["project"], "f": S[i]["file"], "l": S[i]["start"],
                                "k": S[i]["kind"], "g": S[i]["signature"][:160], "d": S[i]["doc"][:160],
                                "score": round(s, 3)} for i, s in res])
        if u.path == "/api/improve":
            return self._json({"ok": False, "error": "POST attendu"}, 405)
        if u.path in ("/", ""):
            self.path = "/app.html"
        return super().do_GET()


    def do_POST(self):
        route = urlparse(self.path).path
        if route not in ("/api/improve", "/api/analyse"):
            return self._json({"ok": False, "error": "inconnu"}, 404)
        # En-tête personnalisé : un autre site ne peut pas l'envoyer sans pré-vérification CORS, que ce serveur refuse.
        if self.headers.get("X-Nexus") != "1":
            return self._json({"ok": False, "error": "requête refusée"}, 403)
        if route == "/api/analyse":  # relance l'analyse sur l'index actuel (pas de réindexation)
            from .report import build_report, candidates
            with self.lock:
                root = Path(self.directory).parent
                (root / "reports" / "latest.md").write_text(build_report(self.ix))
                type(self).cands = {c["id"]: c for c in candidates(self.ix)}
                (root / "reports" / "app.html").write_text(render(root, self.ix))
            return self._json({"ok": True, "count": len(self.cands)})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
        except ValueError:
            return self._json({"ok": False, "error": "JSON invalide"}, 400)
        c = self.cands.get(body.get("id"))
        if not c:
            return self._json({"ok": False, "error": "amélioration inconnue"}, 404)
        path = self.paths.get(c["project"])
        if not path or not Path(path).exists():
            return self._json({"ok": False, "error": f"dossier du projet introuvable : {path}"})
        claude = shutil.which("claude")
        if not claude:
            return self._json({"ok": False, "error": "Claude Code (commande `claude`) introuvable. Copie la consigne à la place."})
        cmd = f"cd {shlex.quote(str(path))} && {shlex.quote(claude)} {shlex.quote(c['prompt'])}"
        if platform.system() == "Darwin":
            script = 'tell application "Terminal" to do script ' + json.dumps(cmd) + '\ntell application "Terminal" to activate'
            subprocess.Popen(["osascript", "-e", script])
        else:
            term = shutil.which("x-terminal-emulator") or shutil.which("gnome-terminal")
            if not term:
                return self._json({"ok": False, "error": "aucun terminal trouvé. Copie la consigne à la place."})
            subprocess.Popen([term, "--", "bash", "-lc", cmd])
        return self._json({"ok": True})


def serve(root: Path, port: int = 8765, open_browser: bool = True):
    ix = Index(root)
    (root / "reports").mkdir(exist_ok=True)
    (root / "reports" / "app.html").write_text(render(root, ix))
    ix.embedder()  # charge le modèle une fois, avant la première requête
    from . import config as cfgmod
    from .index import project_root
    from .report import candidates
    _Handler.ix = ix
    _Handler.cands = {c["id"]: c for c in candidates(ix)}
    _, projects = cfgmod.load(root)
    _Handler.paths = {p.name: str(project_root(root, p)) for p in projects}
    httpd = ThreadingHTTPServer(("127.0.0.1", port), partial(_Handler, directory=str(root / "reports")))
    url = f"http://127.0.0.1:{port}/"
    print(f"Nexus est ouvert sur {url}  (Ctrl+C pour arrêter)")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêté.")
