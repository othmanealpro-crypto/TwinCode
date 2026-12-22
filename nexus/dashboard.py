"""Tableau de bord HTML de tous les projets : une fiche par projet, la matrice des connexions,
et des liens vers les circuits. Style « index d'archive » du répertoire styles/."""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from . import config as cfgmod
from .explore import detect_stack
from .index import Index, project_root


def _git(path: Path, *args) -> str:
    r = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _readme_intro(root: Path) -> str:
    for name in ("README.md", "readme.md", "README.MD", "README"):
        f = root / name
        if f.exists():
            for block in re.split(r"\n\s*\n", f.read_text(errors="replace")):
                b = block.strip()
                if b and not b.startswith(("#", "!", "<", "[!", "```", "|", "---")):
                    b = re.sub(r"[*_`>]", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b))
                    t = " ".join(b.split())
                    return t if len(t) <= 280 else t[:280].rsplit(" ", 1)[0] + "…"
    return ""


def _mtime(pr: Path, files) -> str:
    import datetime
    best = 0.0
    for f in files:
        try:
            best = max(best, (pr / f).stat().st_mtime)
        except OSError:
            pass
    return datetime.date.fromtimestamp(best).isoformat() if best else ""


def collect(root: Path, ix: Index) -> dict:
    _, projects = cfgmod.load(root)
    S = ix.symbols
    by = defaultdict(list)
    for i, s in enumerate(S):
        if not s.get("reference"):
            by[s["project"]].append(i)
    cross = Counter()
    pair = Counter()
    for a, b, w in ix.edges["semantic"]:
        pa, pb = S[a]["project"], S[b]["project"]
        if pa != pb and not (S[a].get("reference") or S[b].get("reference")):
            cross[pa] += 1
            cross[pb] += 1
            pair[tuple(sorted((pa, pb)))] += 1
    fan_in = Counter(b for a, b in ix.edges["calls"])
    cards = []
    for p in projects:
        if p.reference or p.name not in by:
            continue
        ids = by[p.name]
        syms = [S[i] for i in ids]
        funcs = [s for s in syms if s["kind"] != "class"]
        pr = project_root(root, p)
        stack = detect_stack(pr) if pr.exists() else {"languages": [], "keywords": []}
        last = _git(pr, "log", "-1", "--format=%cs") if pr.exists() else ""
        src = "git" if last else ""
        if not last and pr.exists():  # pas de git : date du fichier indexé modifié le plus récemment
            last, src = _mtime(pr, {s["file"] for s in syms}), "fichiers"
        comm = Counter(s.get("community") or s["file"].rsplit("/", 1)[-1] for s in funcs)
        hubs = sorted(ids, key=lambda i: -fan_in[i])[:6]
        url = f"https://github.com/{p.repo}" if p.repo and "://" not in p.repo else (p.repo or "")
        cards.append({
            "name": p.name, "url": url, "tags": list(p.tags), "intro": _readme_intro(pr) if pr.exists() else "",
            "languages": dict(Counter(s["lang"] for s in syms).most_common()),
            "stack": stack.get("keywords", []), "last": last, "lastSrc": src,
            "files": len({s["file"] for s in syms}), "methods": len(funcs),
            "classes": sum(1 for s in syms if s["kind"] == "class"),
            "lines": sum(s["lines"] for s in syms if s["kind"] != "class"),
            "doc": round(100 * sum(1 for s in funcs if s["doc"]) / max(1, len(funcs))),
            "long": sum(1 for s in funcs if s["lines"] > 50),
            "cross": cross[p.name],
            "subsystems": [c for c, _ in comm.most_common(5)],
            "hubs": list(dict.fromkeys(S[i]["qualname"] for i in hubs if fan_in[i] > 0)),
        })
    names = [c["name"] for c in cards]
    matrix = [[pair.get(tuple(sorted((a, b))), 0) if a != b else None for b in names] for a in names]
    return {"cards": cards, "names": names, "matrix": matrix,
            "generated": dt.date.today().isoformat(), "embedder": ix.meta["embedder"]}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>TwinCode · mes projets</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#f1eee6;--ink:#1c1b19;--card:#fbf9f4;--accent:#2f5d50;--line:#cfc8b8;--mute:#6f6a5e;--warn:#9b2c2c}
@media (prefers-color-scheme:dark){:root{--bg:#171614;--ink:#ebe6da;--card:#201f1c;--accent:#7fb8a4;--line:#36332d;--mute:#9a9486;--warn:#e07a6f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 ui-serif,Georgia,"Iowan Old Style",serif}
.mono,.meta,.num,th,td,.tag,nav{font-family:ui-monospace,"SF Mono",Menlo,monospace}
main{max-width:1180px;margin:0 auto;padding:40px 24px 80px}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;border-bottom:1px solid var(--ink);padding-bottom:16px}
h1{font-size:40px;line-height:1.05;margin:0;letter-spacing:-.02em;font-weight:600}
nav{display:flex;gap:16px;font-size:13px}nav a{color:var(--ink)}
.meta{font-size:12px;color:var(--mute)}
.totals{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));border-bottom:1px solid var(--line)}
.totals div{padding:16px 0}.totals b{display:block;font:600 28px/1.1 ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}
.controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:28px 0 12px}
.controls label{font-size:12px;color:var(--mute);font-family:ui-monospace,Menlo,monospace}
select,input{font:13px ui-monospace,Menlo,monospace;padding:6px 8px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:4px}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px}
article{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:18px 18px 14px;display:flex;flex-direction:column;gap:10px}
article h2{font-size:22px;margin:0;font-weight:600;letter-spacing:-.01em}
.no{font:12px ui-monospace,Menlo,monospace;color:var(--mute)}
.intro{margin:0;color:var(--ink);font-size:14px}
.bar{display:flex;height:6px;border-radius:3px;overflow:hidden;background:var(--line)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:8px 0}
.stats div{font-size:11px;color:var(--mute);font-family:ui-monospace,Menlo,monospace}.stats b{display:block;font-size:17px;color:var(--ink);font-variant-numeric:tabular-nums}
.tags{display:flex;flex-wrap:wrap;gap:6px}.tag{font-size:11px;border:1px solid var(--line);border-radius:3px;padding:1px 6px;color:var(--mute)}
.row{font-size:13px}.row span{color:var(--mute);font:12px ui-monospace,Menlo,monospace;margin-right:6px}
.links{display:flex;gap:14px;margin-top:auto;font:13px ui-monospace,Menlo,monospace}.links a{color:var(--accent)}
.warn{color:var(--warn)}
h3{font-size:20px;margin:48px 0 12px;font-weight:600}
table{border-collapse:collapse;font-size:12px}th,td{border:1px solid var(--line);padding:6px 8px;text-align:center;font-variant-numeric:tabular-nums}
th{font-weight:500;color:var(--mute);background:var(--card)}td.self{background:transparent;color:var(--line)}
.legend{display:flex;gap:12px;flex-wrap:wrap;font:12px ui-monospace,Menlo,monospace;color:var(--mute);margin-top:8px}.dot{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:4px}
.scroll{overflow-x:auto}
</style></head><body><main>
<header><div><p class="meta" id="gen"></p><h1>Mes projets</h1></div>
<nav aria-label="Vues"><a href="graph.html">Graphe des connexions</a><a href="latest.md">Rapport</a></nav></header>
<section class="totals" id="totals" aria-label="Totaux"></section>
<div class="controls"><label for="sort">Trier par</label>
<select id="sort"><option value="methods">méthodes</option><option value="cross">connexions inter-projets</option><option value="last">dernière activité</option><option value="doc">documentation</option><option value="name">nom</option></select>
<label for="filter">Filtrer</label><input id="filter" placeholder="techno, nom…"></div>
<section class="grid" id="grid" aria-live="polite"></section>
<h3>Qui ressemble à qui</h3><p class="meta">Nombre de connexions sémantiques entre deux projets. Plus la case est foncée, plus les projets partagent de méthodes proches.</p>
<div class="scroll"><table id="matrix"></table></div>
</main>
<script>
const D=__DATA__;
const LANG={python:"#3572A5",java:"#b07219",dart:"#00B4AB",javascript:"#c9a227",typescript:"#3178c6",kotlin:"#A97BFF"};
const $=id=>document.getElementById(id);const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
$('gen').textContent='Index du '+D.generated+' · embeddings '+D.embedder.backend+(D.embedder.model?' / '+D.embedder.model:'');
const sum=k=>D.cards.reduce((a,c)=>a+c[k],0);
[['projets',D.cards.length],['méthodes',sum('methods')],['classes',sum('classes')],['lignes de code',sum('lines')],['connexions inter-projets',Math.round(sum('cross')/2)]].forEach(([l,v])=>{const d=el('div');const b=el('b',null,v.toLocaleString('fr-FR'));d.append(b,el('span','meta',l));$('totals').append(d)});
function card(c,i){const a=el('article');a.append(el('span','no','N° '+String(i+1).padStart(3,'0')+(c.last?' · dernière activité '+c.last:'')));
 a.append(el('h2',null,c.name));if(c.intro)a.append(el('p','intro',c.intro));
 const bar=el('div','bar');const tot=Object.values(c.languages).reduce((x,y)=>x+y,0);const lg=el('div','legend');
 Object.entries(c.languages).forEach(([l,n])=>{const s=el('span');s.style.width=(100*n/tot)+'%';s.style.background=LANG[l]||'#888';s.title=l;bar.append(s);const t=el('span');const d=el('i','dot');d.style.background=LANG[l]||'#888';t.append(d,document.createTextNode(l));lg.append(t)});
 a.append(bar,lg);
 const st=el('div','stats');[['méthodes',c.methods],['fichiers',c.files],['doc',c.doc+' %'],['inter-projets',c.cross]].forEach(([l,v])=>{const d=el('div');d.append(el('b',null,v),document.createTextNode(l));st.append(d)});a.append(st);
 const tags=el('div','tags');[...new Set([...c.stack,...c.tags])].forEach(t=>tags.append(el('span','tag',t)));if(tags.children.length)a.append(tags);
 if(c.subsystems.length){const r=el('div','row');r.append(el('span',null,'sous-systèmes'),document.createTextNode(c.subsystems.join(' · ')));a.append(r)}
 if(c.hubs.length){const r=el('div','row');r.append(el('span',null,'méthodes clés'),document.createTextNode(c.hubs.join(' · ')));a.append(r)}
 if(c.long){const r=el('div','row warn');r.append(el('span',null,'à découper'),document.createTextNode(c.long+' fonction'+(c.long>1?'s':'')+' de plus de 50 lignes'));a.append(r)}
 const ln=el('div','links');const ci=el('a',null,'Voir le circuit');ci.href='circuits/'+encodeURIComponent(c.name)+'.html';ln.append(ci);
 if(/^https:\/\//.test(c.url)){const g=el('a',null,'GitHub');g.href=c.url;g.rel='noopener';ln.append(g)}a.append(ln);return a}
function render(){const k=$('sort').value,q=$('filter').value.toLowerCase();
 const list=D.cards.filter(c=>!q||(c.name+' '+c.tags.join(' ')+' '+c.stack.join(' ')+' '+Object.keys(c.languages).join(' ')+' '+c.intro).toLowerCase().includes(q))
  .sort((a,b)=>k==='name'?a.name.localeCompare(b.name):k==='last'?(b.last||'').localeCompare(a.last||''):b[k]-a[k]);
 $('grid').replaceChildren(...list.map((c)=>card(c,D.cards.indexOf(c))));if(!list.length)$('grid').append(el('p','meta','Aucun projet ne correspond à ce filtre.'))}
$('sort').addEventListener('change',render);$('filter').addEventListener('input',render);render();
const mx=Math.max(1,...D.matrix.flat().filter(v=>v!=null));const tb=$('matrix');const hr=el('tr');hr.append(el('th'));D.names.forEach(n=>hr.append(el('th',null,n)));tb.append(hr);
D.names.forEach((n,i)=>{const tr=el('tr');tr.append(el('th',null,n));D.matrix[i].forEach(v=>{const td=el('td',v==null?'self':null,v==null?'—':v);if(v){const a=.08+.62*v/mx;td.style.background='color-mix(in srgb, var(--accent) '+Math.round(a*100)+'%, transparent)';if(a>.45)td.style.color='var(--card)'}tr.append(td)});tb.append(tr)});
</script></body></html>"""


def render(root: Path, ix: Index) -> str:
    data = json.dumps(collect(root, ix), ensure_ascii=False).replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", data)
