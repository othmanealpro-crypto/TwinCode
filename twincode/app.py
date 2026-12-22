"""Interface unique : une application qui réunit projets, graphe, circuits, recherche,
rapport et styles. `twincode app` écrit reports/app.html ; `twincode serve` la sert en local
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



def _styles_dir(root: Path) -> Path:
    """Le répertoire de styles du hub, sinon celui livré avec TwinCode."""
    d = root / "styles"
    return d if d.exists() else Path(__file__).resolve().parent.parent / "styles"

def _styles(root: Path) -> list[dict]:
    out = []
    for f in sorted((_styles_dir(root)).glob("*.md")):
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


def _archi(root: Path) -> dict:
    """Architecture de chaque projet (interface, API, services, base) pour l'onglet Rapport."""
    from .architecture import analyse_all, to_markdown
    try:
        out = analyse_all(root, log=lambda *a: None)
    except Exception:
        return {}
    for a in out.values():
        a["md"] = to_markdown(a)
    return out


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
    kfile = _styles_dir(root) / "bricks.json"
    bricks = json.loads(kfile.read_text()) if kfile.exists() else {"cats": [], "bricks": [], "presets": []}
    bfile = _styles_dir(root) / "buttons.json"
    buttons = json.loads(bfile.read_text()) if bfile.exists() else []
    guide = (_styles_dir(root) / "README.md").read_text() if (_styles_dir(root) / "README.md").exists() else ""
    from .report import candidates
    from .dashboard import collect as dash_collect
    try:
        cards = dash_collect(root, ix)["cards"]
    except Exception:
        cards = []
    return {"cards": cards, "improvements": candidates(ix), "pairs": [[a, b, n] for (a, b), n in pairs.most_common(15)], "symbols": syms, "circuits": circuits, "report": report, "styles": _styles(root),
            "styleGuide": guide, "buttons": buttons, "bricks": bricks, "styleButtons": STYLE_BUTTONS, "meta": ix.meta,
            "archi": _archi(root), "hub": _hub(root)}


def _hub(root: Path) -> list[dict]:
    """Tous les projets de twincode.toml, indexés ou non, pour le choix des projets."""
    from . import config as cfgmod
    try:
        _, projects = cfgmod.load(root)
    except Exception:
        return []
    return [{"name": p.name, "exclude": p.exclude, "where": p.path or p.repo or ""}
            for p in projects if not p.reference]


TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr" data-theme="glass"><head><meta charset="utf-8"><title>TwinCode</title><script>try{const L=localStorage,O="nex"+"us-";Object.keys(L).forEach(k=>{if(k.startsWith(O)){const n="twincode-"+k.slice(O.length);if(L.getItem(n)===null)L.setItem(n,L.getItem(k));L.removeItem(k)}});document.documentElement.dataset.theme=L.getItem("twincode-theme")||"glass";if((L.getItem("twincode-rail")||"mini")==="mini")document.documentElement.classList.add("side-mini")}catch(e){}</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#f1eee6;--ink:#1c1b19;--card:#fbf9f4;--accent:#2f5d50;--line:#cfc8b8;--mute:#6f6a5e;--side:#e8e4d9;--series:#257de0;--series-h:#1b64be}
@media (prefers-color-scheme:dark){:root{--bg:#171614;--ink:#ebe6da;--card:#201f1c;--accent:#7fb8a4;--line:#36332d;--mute:#9a9486;--side:#1c1b19;--series:#338ced;--series-h:#6aabf1}}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 ui-serif,Georgia,serif;display:grid;grid-template-columns:var(--sw,220px) 1fr;transition:grid-template-columns .3s var(--ease-side)}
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

/* ===== Thème verre ===== */
[data-theme=glass]{--ink:#14161c;--mute:#5d6372;--accent:#3b5bdb;--line:rgba(20,22,40,.10);--card:rgba(255,255,255,.62);--side:rgba(255,255,255,.45);--bg:#eef0f7;--series:#3b5bdb;--series-h:#2f4ac0;--glass-b:rgba(255,255,255,.75);--glass-s:0 1px 0 rgba(255,255,255,.7) inset,0 10px 30px -12px rgba(30,35,70,.25);--a1:#c3d4ff;--a2:#ffd9e8;--a3:#c9f2e6;--a4:#fff1c7}
@media (prefers-color-scheme:dark){[data-theme=glass]{--ink:#eceef6;--mute:#9aa1b4;--accent:#8ea8ff;--line:rgba(255,255,255,.09);--card:rgba(28,31,44,.58);--side:rgba(22,24,36,.55);--bg:#0c0e16;--series:#8ea8ff;--series-h:#b3c4ff;--glass-b:rgba(255,255,255,.10);--glass-s:0 1px 0 rgba(255,255,255,.06) inset,0 14px 40px -14px rgba(0,0,0,.6);--a1:#1d2b6b;--a2:#4a1d4f;--a3:#0f4b47;--a4:#3d2f12}}
[data-theme=glass] body{font:14.5px/1.5 ui-sans-serif,-apple-system,"SF Pro Text","Inter",system-ui,sans-serif;background:var(--bg);gap:14px;padding:14px;grid-template-columns:var(--sw,232px) 1fr}
[data-theme=glass] body::before{content:"";position:fixed;inset:-20%;z-index:-1;background:radial-gradient(40% 45% at 15% 20%,var(--a1),transparent 70%),radial-gradient(35% 40% at 85% 15%,var(--a2),transparent 70%),radial-gradient(45% 45% at 70% 85%,var(--a3),transparent 70%),radial-gradient(35% 35% at 20% 90%,var(--a4),transparent 70%);filter:blur(10px);animation:aurora 40s ease-in-out infinite alternate}
@keyframes aurora{to{transform:translate3d(3%,-2%,0) rotate(6deg) scale(1.05)}}
[data-theme=glass] .glass,[data-theme=glass] aside,[data-theme=glass] main{background:var(--card);border:1px solid var(--glass-b);box-shadow:var(--glass-s);backdrop-filter:blur(22px) saturate(160%);-webkit-backdrop-filter:blur(22px) saturate(160%);border-radius:20px}
[data-theme=glass] aside{background:var(--side);height:calc(100vh - 28px);position:sticky;top:14px}
[data-theme=glass] main{height:calc(100vh - 28px);overflow:hidden}
[data-theme=glass] .brand{font:650 21px/1 ui-sans-serif,-apple-system,system-ui,sans-serif;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
[data-theme=glass] .brand::before{content:"";width:26px;height:26px;border-radius:8px;background:conic-gradient(from 210deg,#3b5bdb,#e64980,#12b886,#fab005,#3b5bdb);box-shadow:0 0 0 1px var(--glass-b) inset}
[data-theme=glass] .brand small{width:100%}
[data-theme=glass] nav button{border-radius:11px;padding:9px 10px;gap:10px;justify-content:flex-start;font:500 13.5px/1 ui-sans-serif,-apple-system,system-ui,sans-serif;transition:background .15s}
[data-theme=glass] nav button svg{flex:none;opacity:.75}[data-theme=glass] nav button kbd{margin-left:auto;font:11px ui-monospace,Menlo,monospace}
[data-theme=glass] nav button:hover{background:rgba(127,127,160,.12)}
[data-theme=glass] nav button[aria-current=page]{background:var(--card);box-shadow:0 0 0 1px var(--glass-b) inset,0 4px 14px -6px rgba(30,35,70,.3)}
[data-theme=glass] nav button[aria-current=page] svg{opacity:1;color:var(--accent)}
[data-theme=glass] iframe{border-radius:0 0 20px 20px;background:transparent}
[data-theme=glass] .bar{border-bottom:1px solid var(--line)}
[data-theme=glass] input,[data-theme=glass] select{background:rgba(255,255,255,.5);border:1px solid var(--glass-b);border-radius:10px}
@media (prefers-color-scheme:dark){[data-theme=glass] input,[data-theme=glass] select{background:rgba(255,255,255,.06)}}
[data-theme=glass] .chart,[data-theme=glass] .bc,[data-theme=glass] .st{background:var(--card);border:1px solid var(--glass-b);border-radius:16px;box-shadow:var(--glass-s)}
[data-theme=glass] .stage{background:rgba(255,255,255,.55);border-radius:16px 16px 0 0}
[data-theme=glass] .acts button,[data-theme=glass] .subtabs button{border-radius:10px;border:1px solid var(--glass-b);background:rgba(255,255,255,.45)}
[data-theme=glass] .acts button.go{background:var(--accent);color:#fff;border-color:transparent}
[data-theme=glass] .md,[data-theme=glass] .res b,[data-theme=glass] .chart h3,[data-theme=glass] .st h3,[data-theme=glass] .bc h3{font-family:ui-sans-serif,-apple-system,system-ui,sans-serif}
[data-theme=glass] section.on{animation:fadein .22s ease-out}
@keyframes fadein{from{opacity:0;transform:translateY(4px)}}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){[data-theme=glass]{--card:rgba(255,255,255,.94);--side:rgba(245,246,251,.96)}}
@media (prefers-reduced-transparency:reduce){[data-theme=glass]{--card:#fff;--side:#f4f5fa}[data-theme=glass] body::before{display:none}}
@media (prefers-reduced-motion:reduce){[data-theme=glass] body::before,[data-theme=glass] section.on{animation:none}}
/* ===== Suivi ===== */
.hello{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:18px}
.hello h1{margin:0;font-size:30px;letter-spacing:-.02em;font-weight:650}.hello p{margin:4px 0 0;color:var(--mute);font-size:13px}
.qa{display:flex;gap:8px;flex-wrap:wrap}.qa button{font:500 13px/1 ui-sans-serif,system-ui,sans-serif;padding:9px 12px;border-radius:11px;border:1px solid var(--glass-b,var(--line));background:var(--card);color:var(--ink);cursor:pointer;display:inline-flex;gap:7px;align-items:center}
.qa button:hover{border-color:var(--accent)}.qa button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}.qa kbd{font:11px ui-monospace,Menlo,monospace;color:var(--mute)}
.grid-s{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}
.tile{grid-column:span 3;padding:16px 18px;border-radius:18px;background:var(--card);border:1px solid var(--glass-b,var(--line));box-shadow:var(--glass-s,none)}
.tile b{display:block;font:650 30px/1.1 ui-sans-serif,-apple-system,system-ui,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:-.02em}.tile span{font-size:12.5px;color:var(--mute)}
.panel{padding:18px 20px;border-radius:18px;background:var(--card);border:1px solid var(--glass-b,var(--line));box-shadow:var(--glass-s,none);min-width:0}
.panel h2{margin:0 0 2px;font:600 15px/1.3 ui-sans-serif,-apple-system,system-ui,sans-serif}.panel .sub{margin:0 0 12px;font-size:12px;color:var(--mute)}
.span6{grid-column:span 6}
.tile em.dl{display:block;font-style:normal;font-size:11.5px;color:var(--mute);margin-top:4px}.tile em.dl.up::first-letter,.tile em.dl.up{color:#12a594}.tile em.dl.down{color:#d6604d}
.mbar{width:100%;height:auto;display:block}.mbar text{font:11px ui-sans-serif,system-ui,sans-serif;fill:var(--mute)}.mbar text.v{fill:var(--ink);font-weight:600}.mbar g:hover path{fill:var(--series-h)}
.focus .fname{font:650 20px/1.2 ui-sans-serif,-apple-system,system-ui,sans-serif;display:flex;align-items:center;margin-top:4px}.focus .fimp{margin:10px 0;font-size:13px;padding:10px 12px;border-radius:12px;background:rgba(127,127,160,.1)}.focus{display:flex;flex-direction:column}
.next .pact button.go{background:var(--accent);color:#fff;border-color:transparent}.next .pact button:disabled{opacity:.5;cursor:default}
.lbar.big{height:12px;border-radius:6px;margin:6px 0 12px}.llist{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px}.llist em{font-style:normal;color:var(--mute);font-variant-numeric:tabular-nums}.span4{grid-column:span 4}.span8{grid-column:span 8}.span12{grid-column:span 12}
.ring{display:flex;gap:18px;align-items:center}.ring svg{flex:none}.ring .legend2{display:flex;flex-direction:column;gap:6px;font-size:13px}
.ring .legend2 span{display:flex;justify-content:space-between;gap:14px}.ring .legend2 em{font-style:normal;color:var(--mute);font-variant-numeric:tabular-nums}
.prow{display:grid;grid-template-columns:minmax(0,1fr) 110px 48px;gap:10px;align-items:center;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px;cursor:pointer}
.prow:last-child{border-bottom:0}.prow:hover .pn{color:var(--accent)}.prow:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.pn{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pm{font-size:11.5px;color:var(--mute)}
.meter{height:6px;border-radius:3px;background:rgba(127,127,160,.18);overflow:hidden}.meter i{display:block;height:100%;border-radius:3px;background:var(--series)}
.num{text-align:right;font:12px ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}
.tl{display:flex;flex-direction:column;gap:2px}.tl .prow{grid-template-columns:minmax(0,1fr) auto}
.dotlang{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;vertical-align:middle}
.next{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}.next:last-child{border-bottom:0}
.next>div{min-width:0}.next>div:first-child{flex:1}nav button svg{flex:none}nav button{display:flex;align-items:center;gap:9px;justify-content:flex-start;text-align:left}nav button kbd{margin-left:auto}[data-theme=glass] main{border-left:1px solid var(--glass-b)}
.next button{font:500 12px/1 ui-sans-serif,system-ui,sans-serif;padding:7px 10px;border-radius:9px;border:0;background:var(--accent);color:#fff;cursor:pointer;flex:none}.next button:disabled{opacity:.5;cursor:default}
@media (max-width:1100px){.tile{grid-column:span 6}.span6,.span4,.span8{grid-column:span 12}}
/* ===== Palette ⌘K ===== */
#pal{position:fixed;inset:0;background:rgba(10,12,20,.28);display:none;place-items:start center;padding-top:12vh;z-index:20}
#pal.on{display:grid}#pal .box{width:min(640px,92vw);border-radius:18px;padding:10px;background:var(--card);border:1px solid var(--glass-b,var(--line));box-shadow:0 30px 80px -20px rgba(0,0,0,.45);backdrop-filter:blur(26px) saturate(170%);-webkit-backdrop-filter:blur(26px) saturate(170%)}
#pal input{width:100%;font-size:17px;padding:12px 14px;border:0;background:transparent;color:var(--ink);outline:none}
#pal ul{list-style:none;margin:0;padding:4px 0 0;max-height:50vh;overflow:auto;border-top:1px solid var(--line)}#pal li{padding:9px 12px;border-radius:10px;cursor:pointer;font-size:13.5px;display:flex;justify-content:space-between;gap:12px}
#pal li[aria-selected=true],#pal li:hover{background:rgba(127,127,160,.15)}#pal li small{color:var(--mute);font:11.5px ui-monospace,Menlo,monospace}
.themebtn{all:unset;cursor:pointer;font:11px ui-monospace,Menlo,monospace;color:var(--mute);padding:0 8px}.themebtn:focus-visible{outline:2px solid var(--accent)}
__LEGO_CSS__
__PROJ_CSS__
__ARCHI_CSS__
/* Barre latérale rétractable : rail d'icônes, déploiement au survol */
:root{--ease-side:cubic-bezier(.32,.72,0,1)}html.side-mini{--sw:68px}
aside{position:relative;z-index:30;min-width:0;transition:width .3s var(--ease-side),box-shadow .3s var(--ease-side),background-color .3s}
nav button,.sidetog,.themebtn,.brand{white-space:nowrap}
.lbl{display:inline-block;transition:opacity .2s .05s,transform .3s var(--ease-side)}
.brand small,.foot,.themebtn,nav kbd{transition:opacity .2s .05s,visibility .2s}
.sidetog{all:unset;cursor:pointer;display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:11px;font:500 12.5px/1 ui-sans-serif,-apple-system,system-ui,sans-serif;color:var(--mute);transition:background .15s,color .15s}
.sidetog:hover{background:rgba(127,127,160,.12);color:var(--ink)}.sidetog:focus-visible{outline:2px solid var(--accent)}
.sidetog svg{flex:none;transition:transform .3s var(--ease-side)}
html.side-mini aside{width:68px;overflow:hidden}
/* repliée, le contenu garde sa mise en page dépliée (coupée au bord) : rien ne bouge au survol */
html.side-mini aside>:is(.brand,.foot){width:204px;flex:none}
html.side-mini aside.peek{width:232px;box-shadow:0 24px 60px -18px rgba(20,24,50,.45),0 0 0 1px var(--glass-b,var(--line))}
html.side-mini:not([data-theme=glass]) aside.peek{background:var(--bg)}
html.side-mini aside:not(.peek) .lbl{opacity:0;transform:translateX(-8px);transition-delay:0s}
html.side-mini aside:not(.peek) :is(.brand small,.foot,.themebtn,nav kbd){opacity:0;visibility:hidden;transition-delay:0s}
html.side-mini .sidetog svg{transform:rotate(180deg)}
@media (max-width:760px){html.side-mini{--sw:auto}html.side-mini aside,html.side-mini aside.peek{width:auto;box-shadow:none}html.side-mini aside .lbl{opacity:1!important;transform:none!important}.sidetog{display:none}}
@media (prefers-reduced-motion:reduce){body,aside,aside *{transition:none!important}}
</style></head><body>
<aside id="side"><div class="brand"><span class="lbl">TwinCode</span><small id="sub"></small></div>
<nav aria-label="Sections"><button data-v="recherche"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>Recherche <kbd>1</kbd></button><button data-v="suivi"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg>Suivi <kbd>2</kbd></button><button data-v="projets"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>Projets <kbd>3</kbd></button><button data-v="graphe"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="8" r="2.5"/><circle cx="9" cy="18" r="2.5"/><path d="M8.3 7.2 15.6 8M7 8.4l1.4 7.2M10.9 16.4 16.6 10"/></svg>Graphe <kbd>4</kbd></button><button data-v="circuits"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h6v4h4V6h6M4 18h6v-4h4v4h6"/></svg>Circuits <kbd>5</kbd></button><button data-v="stats"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>Statistiques <kbd>6</kbd></button><button data-v="ameliorations"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/></svg>Améliorations <kbd>7</kbd></button><button data-v="rapport"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h8l4 4v14H7z"/><path d="M15 3v4h4M10 12h6M10 16h6"/></svg>Rapport <kbd>8</kbd></button><button data-v="styles"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="8.5" cy="10" r="1.3"/><circle cx="12" cy="7.5" r="1.3"/><circle cx="15.5" cy="10" r="1.3"/><path d="M12 21a3 3 0 0 1 0-6h1.5"/></svg>Styles <kbd>9</kbd></button></nav>
<div class="foot" id="mode"></div><button class="sidetog" id="sidetog" aria-controls="side" aria-expanded="true" title="Réduire la barre ( [ )"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17-5-5 5-5M18 17l-5-5 5-5"/></svg><span class="lbl">Réduire</span></button><button class="themebtn" id="theme">Thème : verre</button></aside><div id="pal" role="dialog" aria-modal="true" aria-label="Recherche rapide"><div class="box"><input id="palq" placeholder="Chercher une méthode, un projet, une section…" autocomplete="off"><ul id="pall" role="listbox"></ul></div></div>
<main>
<section id="v-suivi"><div class="pad" id="suivi"></div></section>
<section id="v-projets"><div class="pad" id="projets"></div></section>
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
$('sub').textContent=projects.length+' projets · '+D.symbols.filter(s=>s.k!=='class').length.toLocaleString('fr-FR')+' méthodes';
let api=false;
// --- navigation
const views=['recherche','suivi','projets','graphe','circuits','stats','ameliorations','rapport','styles'];
function show(v){views.forEach(x=>{$('v-'+x).classList.toggle('on',x===v);document.querySelector('nav [data-v='+x+']').setAttribute('aria-current',x===v?'page':'false')});
 const f=$('v-'+v).querySelector('iframe[data-src]');if(f&&!f.src)f.src=f.dataset.src+'?theme='+(document.documentElement.dataset.theme||'glass');if(v==='projets'&&!$('projets').children.length)projets();enter($('v-'+v));
 if(v==='circuits'&&!$('circframe').src)loadCircuit();if(v==='recherche')$('q').focus();history.replaceState(null,'','#'+v)}
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>show(b.dataset.v)));
// Barre latérale : repliée en rail d'icônes, elle se déploie au survol
(()=>{const R=document.documentElement,A=$('side'),T=$('sidetog'),mini=()=>R.classList.contains('side-mini');
 A.querySelectorAll('nav button').forEach(b=>{[...b.childNodes].forEach(n=>{if(n.nodeType===3&&n.textContent.trim()){const s=document.createElement('span');s.className='lbl';s.textContent=n.textContent.trim();n.replaceWith(s)}});const l=b.querySelector('.lbl');if(l)b.setAttribute('aria-label',l.textContent)});
 const set=(m,save)=>{R.classList.toggle('side-mini',m);A.classList.remove('peek');T.setAttribute('aria-expanded',String(!m));T.querySelector('.lbl').textContent=m?'Épingler':'Réduire';T.title=(m?'Épingler la barre':'Réduire la barre')+' ( [ )';if(save)try{localStorage.setItem('twincode-rail',m?'mini':'full')}catch(e){}};
 let pref=null;try{pref=localStorage.getItem('twincode-rail')}catch(e){}
 set((pref||'mini')==='mini',false);
 let tIn,tOut;const peek=on=>{clearTimeout(tIn);clearTimeout(tOut);if(!mini())return;if(on)tIn=setTimeout(()=>A.classList.add('peek'),110);else tOut=setTimeout(()=>A.classList.remove('peek'),220)};
 A.addEventListener('mouseenter',()=>peek(true));A.addEventListener('mouseleave',()=>peek(false));
 A.addEventListener('focusin',()=>{if(mini())A.classList.add('peek')});A.addEventListener('focusout',e=>{if(!A.contains(e.relatedTarget))A.classList.remove('peek')});
 T.addEventListener('click',()=>set(!mini(),true));
 A.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>{if(mini())setTimeout(()=>A.classList.remove('peek'),180)}));
 document.addEventListener('keydown',e=>{if(e.key!=='['||e.metaKey||e.ctrlKey||e.altKey||(e.target.matches&&e.target.matches('input,select,textarea')))return;e.preventDefault();set(!mini(),true)});
})();

document.addEventListener('keydown',e=>{if((e.target.matches&&e.target.matches('input,select,textarea'))||e.metaKey||e.ctrlKey||e.altKey)return;const n=+e.key;if(n>=1&&n<=9)show(views[n-1]);if(e.key==='/'){e.preventDefault();show('recherche')}});
// --- circuits
D.circuits.forEach(c=>{const o=el('option',null,c);o.value=c;$('circ').append(o)});
function loadCircuit(){$('circframe').src='circuits/'+encodeURIComponent($('circ').value)+'.html?theme='+(document.documentElement.dataset.theme||'glass')}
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
 render(lexical(q,p),'recherche par mots (lance « twincode serve » pour la recherche neuronale)')}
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

// --- styles
function buttonCard(x){const c=el('div','bc');const st=el('div','stage');const host=el('div');const sh=host.attachShadow({mode:'open'});sh.innerHTML='<style>'+x.css+'</style>'+x.html;st.append(host);
 const b=el('div','body');b.append(el('span','tag',x.cat+' · b-'+x.slug),el('h3',null,x.name),el('p',null,x.desc));if(x.avoid)b.append(el('p','avoid','À éviter : '+x.avoid));
 const r=el('div','row2');[['Copier le CSS',x.css],['Copier le HTML',x.html]].forEach(([l,v])=>{const k=el('button','tbtn',l);k.addEventListener('click',async()=>{await navigator.clipboard.writeText(v);k.textContent='Copié'});r.append(k)});b.append(r);c.append(st,b);return c}
function styleOne(s,from){const w=$('styles');w.replaceChildren();w.scrollTop=0;const back=el('button','back','← Atelier');back.addEventListener('click',()=>{lego()});const d=el('div','md');d.innerHTML=md(s.md);w.append(back,d);
 const rec=(D.styleButtons[s.slug]||[]).map(k=>D.buttons.find(x=>x.slug===k)).filter(Boolean);if(rec.length){w.append(el('h2',null,'Boutons conseillés pour ce style'));const grid=el('div','btns');rec.forEach(x=>grid.append(buttonCard(x)));w.append(grid)}
 w.scrollTop=0;back.focus()}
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
const DONE=new Set(JSON.parse(localStorage.getItem('twincode-done')||'[]'));const saveDone=()=>localStorage.setItem('twincode-done',JSON.stringify([...DONE]));
[...new Set(D.improvements.map(c=>c.project))].sort().forEach(p=>{const o=el('option',null,p);o.value=p;$('ip').append(o)});
function imps(){const p=$('ip').value,k=$('ik').value,sd=$('idone').checked,w=$('imp');w.replaceChildren();
 const list=D.improvements.filter(c=>(!p||c.project===p)&&(!k||c.kind===k)&&(sd||!DONE.has(c.id)));
 w.append(el('p','meta',list.length+' améliorations possibles. Rien ne se lance tout seul : tu choisis, Claude Code s\'ouvre dans le projet et te montre le diff avant tout commit.'));
 list.slice(0,150).forEach(c=>{const d=el('div','imp'+(DONE.has(c.id)?' done':''));const h=el('div');h.append(el('span','kind',c.kind),el('b',null,c.title));
  const acts=el('div','acts');const go=el('button','go','Lancer');go.title=api?'Ouvre Claude Code dans le dossier du projet':'Lance « twincode serve » pour activer ce bouton';go.disabled=!api;
  go.addEventListener('click',async()=>{go.disabled=true;go.textContent='Ouverture…';try{const r=await fetch('/api/improve',{method:'POST',headers:{'Content-Type':'application/json','X-TwinCode':'1'},body:JSON.stringify({id:c.id})});const j=await r.json();go.textContent=j.ok?'Ouvert dans le Terminal':'Échec';if(!j.ok)alert(j.error)}catch(e){go.textContent='Échec'}});
  const cp=el('button',null,'Copier la consigne');cp.addEventListener('click',async()=>{await navigator.clipboard.writeText(c.prompt);cp.textContent='Copiée'});
  const dn=el('button',null,DONE.has(c.id)?'Rouvrir':'Fait');dn.addEventListener('click',()=>{DONE.has(c.id)?DONE.delete(c.id):DONE.add(c.id);saveDone();imps()});
  acts.append(go,cp,dn);d.append(h,acts,el('div','meta',c.project+' · '+c.file+':'+c.line+' · '+c.detail));w.append(d)})}
['ip','ik','idone'].forEach(id=>$(id).addEventListener('change',imps));
$('ianalyse').addEventListener('click',async()=>{if(!api){alert('Lance « twincode serve » pour relancer l\'analyse depuis ici, ou « twincode report » dans un terminal.');return}const b=$('ianalyse');b.textContent='Analyse…';
 try{const r=await fetch('/api/analyse',{method:'POST',headers:{'X-TwinCode':'1'}});const j=await r.json();if(j.ok){location.hash='ameliorations';location.reload()}else b.textContent='Échec'}catch(e){b.textContent='Échec'}});
// --- thème
const tb=$('theme');function setTheme(t){document.documentElement.dataset.theme=t;try{localStorage.setItem('twincode-theme',t)}catch(e){}tb.textContent='Thème : '+(t==='glass'?'verre':'archive');document.querySelectorAll('main iframe').forEach(f=>{if(f.src)f.src=f.src.replace(/\?theme=\w+|$/,'?theme='+t)})}
tb.addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='glass'?'archive':'glass'));setTheme(document.documentElement.dataset.theme||'glass');
// --- suivi
const LANGC={python:"#3572A5",java:"#b07219",dart:"#00B4AB",javascript:"#d4a72c",typescript:"#3178c6",kotlin:"#A97BFF"};
function ago(d){if(!d)return'—';const n=Math.round((Date.now()-new Date(d+'T12:00:00'))/864e5);return n<=0?"aujourd'hui":n===1?'hier':n<31?'il y a '+n+' j':n<365?'il y a '+Math.round(n/30)+' mois':'il y a '+Math.round(n/365)+' an'+(n>=730?'s':'')}
function health(c){const doc=c.doc,lr=c.methods?c.long/c.methods:0;return Math.max(0,Math.round(100-(100-doc)*.45-Math.min(1,lr*6)*40))}
function suivi(){const w=$('suivi');w.replaceChildren();const C=D.cards,F=D.symbols.filter(s=>s.k!=='class'),hr=new Date().getHours();
 const todoL=D.improvements.filter(c=>!DONE.has(c.id)),done=D.improvements.length-todoL.length;
 const W=C.reduce((a,c)=>a+c.methods,0)||1,hub=Math.round(C.reduce((a,c)=>a+health(c)*c.methods,0)/W);
 const now={t:Date.now(),projects:C.length,methods:F.length,todo:todoL.length,done,health:hub};
 let prev=null;try{prev=JSON.parse(localStorage.getItem('twincode-snap'))}catch(e){}
 // l'instantané de référence n'avance que toutes les 6 h, pour que « depuis ta dernière visite » reste parlant
 try{if(!prev||now.t-prev.t>6*36e5)localStorage.setItem('twincode-snap',JSON.stringify(now))}catch(e){}
 const delta=(k,good)=>{if(!prev||prev[k]===undefined)return null;const d=now[k]-prev[k];if(!d)return {t:'stable',c:''};return {t:(d>0?'+':'')+fmt(d),c:(d>0)===good?'up':'down'}};
 const head=el('div','hello');const l=el('div');l.append(el('h1',null,hr<5?'Bonne nuit':hr<12?'Bonjour':hr<18?'Bon après-midi':'Bonsoir'),el('p',null,new Date().toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'})+(prev?' · dernière visite '+agoT(prev.t):' · première visite')));
 const qa=el('div','qa');[['Rechercher','⌘K',()=>openPal()],['Améliorations','7',()=>show('ameliorations')],['Projets','3',()=>show('projets')]].forEach(([t,k,f])=>{const b=el('button');b.append(document.createTextNode(t),el('kbd',null,k));b.addEventListener('click',f);qa.append(b)});
 head.append(l,qa);w.append(head);const g=el('div','grid-s');
 // tuiles avec évolution
 [['projects','projets suivis',true],['methods','méthodes indexées',true],['health','santé moyenne du hub',true],['todo','améliorations à faire',false]].forEach(([k,t,good])=>{const d=el('div','tile');d.append(el('b',null,fmt(now[k])+(k==='health'?'/100':'')),el('span',null,t));const dl=delta(k,good);if(dl){const e=el('em','dl '+dl.c,dl.t+' depuis ta dernière visite');d.append(e)}g.append(d)});
 // activité sur 12 mois
 const act=el('div','panel span8');act.append(el('h2',null,'Activité sur 12 mois'),el('p','sub','Projets selon leur dernière modification : dernier commit git, sinon date du fichier modifié le plus récemment'));
 const months=[];const t0=new Date();for(let i=11;i>=0;i--){const d=new Date(t0.getFullYear(),t0.getMonth()-i,1);months.push({k:d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0'),l:d.toLocaleDateString('fr-FR',{month:'short'}).replace('.',''),n:[]})}
 C.forEach(c=>{if(!c.last)return;const m=months.find(x=>x.k===c.last.slice(0,7));if(m)m.n.push(c.name)});
 const mx=Math.max(1,...months.map(m=>m.n.length)),Wd=720,Hd=170,P=22,bw=(Wd-2*P)/12;const svg=sv('svg',{viewBox:'0 0 '+Wd+' '+Hd,role:'img','aria-label':'Projets actifs par mois'});svg.classList.add('mbar');
 svg.append(sv('line',{x1:P,x2:Wd-P,y1:Hd-P,y2:Hd-P,stroke:'var(--line)'}));
 months.forEach((m,i)=>{const x=P+i*bw,h=(Hd-2*P-14)*m.n.length/mx,y=Hd-P-h;const gg=sv('g');if(m.n.length){gg.append(sv('path',{d:`M${x+bw*.22},${Hd-P} V${y+4} q0,-4 4,-4 h${bw*.56-8} q4,0 4,4 V${Hd-P} Z`,fill:'var(--series)'}));const v=sv('text',{x:x+bw/2,y:y-5,'text-anchor':'middle',class:'v'});v.textContent=m.n.length;gg.append(v)}
  const lb=sv('text',{x:x+bw/2,y:Hd-6,'text-anchor':'middle'});lb.textContent=m.l;gg.append(lb);const hit=sv('rect',{x,y:P,width:bw,height:Hd-2*P,fill:'transparent'});const tt=sv('title');tt.textContent=m.l+' : '+(m.n.length?m.n.join(', '):'aucun projet');hit.append(tt);gg.append(hit);svg.append(gg)});
 act.append(svg);const old=C.filter(c=>c.last&&c.last<months[0].k).length,none=C.filter(c=>!c.last).length;if(old||none)act.append(el('p','sub',(old?old+' projet'+(old>1?'s':'')+' inactif'+(old>1?'s':'')+' depuis plus d\'un an':'')+(old&&none?' · ':'')+(none?none+' sans historique git':'')));g.append(act);
 // focus du jour
 const fo=el('div','panel span4 focus');fo.append(el('h2',null,'Focus du jour'));const recent=C.filter(c=>c.last&&(Date.now()-new Date(c.last))/864e5<=90&&c.methods>=5);const pick=(recent.length?recent:C.filter(c=>c.methods>=5)).slice().sort((a,b)=>health(a)-health(b))[0];
 if(pick){const imp=todoL.find(x=>x.project===pick.name);fo.append(el('p','sub','Un projet actif qui gagnerait le plus à un petit coup de propre'));const nm=el('div','fname');const dt=el('i','dotlang');dt.style.background=LANGC[Object.keys(pick.languages)[0]]||'#999';nm.append(dt,document.createTextNode(pick.name));fo.append(nm,el('p','pm','Santé '+health(pick)+'/100 · '+pick.doc+' % documenté · '+pick.long+' fonction'+(pick.long>1?'s':'')+' à découper'));
  if(imp)fo.append(el('p','fimp',imp.title));const r=el('div','pact');const mk=(t,f)=>{const b=el('button',null,t);b.addEventListener('click',f);return b};
  if(imp)r.append(mk('Copier la consigne',async e=>{try{await navigator.clipboard.writeText(imp.prompt);e.target.textContent='Copiée'}catch(x){e.target.textContent='Copie impossible'}}));r.append(mk('Ses améliorations',()=>{show('ameliorations');$('ip').value=pick.name;imps()}),mk('Circuit',()=>{show('circuits');$('circ').value=pick.name;loadCircuit()}));fo.append(r)}else fo.append(el('p','pm','Rien à signaler.'));g.append(fo);
 // progression
 const pr=el('div','panel span4');pr.append(el('h2',null,'Progression'),el('p','sub','Améliorations marquées « Fait »'));const tot=D.improvements.length,pct=tot?done/tot:0;
 const R=46,Cc=2*Math.PI*R;const s2=sv('svg',{width:120,height:120,viewBox:'0 0 120 120',role:'img','aria-label':done+' sur '+tot+' faites'});s2.append(sv('circle',{cx:60,cy:60,r:R,fill:'none',stroke:'rgba(127,127,160,.2)','stroke-width':10}));s2.append(sv('circle',{cx:60,cy:60,r:R,fill:'none',stroke:'var(--series)','stroke-width':10,'stroke-linecap':'round','stroke-dasharray':Cc,'stroke-dashoffset':Cc*(1-pct),transform:'rotate(-90 60 60)'}));
 const tx=sv('text',{x:60,y:66,'text-anchor':'middle','font-size':22,'font-weight':650,fill:'currentColor'});tx.textContent=Math.round(pct*100)+' %';s2.append(tx);const lg=el('div','legend2');const kinds={};D.improvements.forEach(c=>{kinds[c.kind]=kinds[c.kind]||[0,0];kinds[c.kind][1]++;if(DONE.has(c.id))kinds[c.kind][0]++});
 Object.entries(kinds).forEach(([k,[a,b]])=>{const r=el('span');r.append(document.createTextNode(k),el('em',null,a+' / '+b));lg.append(r)});const ring=el('div','ring');ring.append(s2,lg);pr.append(ring);g.append(pr);
 // activité récente
 const ar=el('div','panel span4');ar.append(el('h2',null,'Activité récente'),el('p','sub','Dernière modification, du plus récent au plus ancien'));const tl=el('div','tl');
 C.filter(c=>c.last).sort((a,b)=>b.last.localeCompare(a.last)).slice(0,6).forEach(c=>{const r=el('div','prow');r.tabIndex=0;const n=el('div','pn');const dt=el('i','dotlang');dt.style.background=LANGC[Object.keys(c.languages)[0]]||'#999';n.append(dt,document.createTextNode(c.name));r.append(n,el('span','pm',ago(c.last)));r.addEventListener('click',()=>{show('circuits');$('circ').value=c.name;loadCircuit()});tl.append(r)});
 if(!tl.children.length)tl.append(el('p','pm','Pas de dates : les projets ne sont pas des dépôts git.'));ar.append(tl);g.append(ar);
 // à reprendre
 const dz=el('div','panel span4');dz.append(el('h2',null,'À reprendre'),el('p','sub','Projets en pause depuis plus de 3 mois, les plus gros d\'abord'));const dorm=C.filter(c=>c.last&&(Date.now()-new Date(c.last))/864e5>90).sort((a,b)=>b.methods-a.methods).slice(0,6);
 dorm.forEach(c=>{const r=el('div','prow');r.tabIndex=0;r.style.gridTemplateColumns='minmax(0,1fr) auto';r.append(el('div','pn',c.name),el('span','pm',ago(c.last)));r.title=fmt(c.methods)+' méthodes';r.addEventListener('click',()=>{show('projets');pjQ=c.name;projets()});dz.append(r)});if(!dorm.length)dz.append(el('p','pm','Aucun : tous tes projets ont bougé ces 3 derniers mois.'));g.append(dz);
 // santé
 const he=el('div','panel span6');he.append(el('h2',null,'Santé des projets'),el('p','sub','Sur 100 : documentation et fonctions trop longues. Les plus fragiles d\'abord.'));
 C.filter(c=>c.methods>=5).map(c=>[c,health(c)]).sort((a,b)=>a[1]-b[1]).slice(0,7).forEach(([c,sc])=>{const r=el('div','prow');r.tabIndex=0;const n=el('div');n.append(el('div','pn',c.name),el('div','pm',c.doc+' % documenté · '+c.long+' fonction'+(c.long>1?'s':'')+' à découper'));const m=el('div','meter');const i=el('i');i.style.width=sc+'%';m.append(i);r.append(n,m,el('span','num',sc));r.addEventListener('click',()=>{show('ameliorations');$('ip').value=c.name;imps()});he.append(r)});g.append(he);
 // prochaines actions
 const nx=el('div','panel span6');nx.append(el('h2',null,'Prochaines actions'),el('p','sub','Les pistes les plus utiles. Rien ne part sans ton clic.'));
 todoL.slice(0,6).forEach(c=>{const r=el('div','next');const t=el('div');t.append(el('div','pn',c.title),el('div','pm',c.project+' · '+c.detail));const bx=el('div','pact');bx.style.margin='0';bx.style.flexWrap='nowrap';
  const cp=el('button',null,'Copier');cp.title='Copier la consigne pour Claude';cp.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(c.prompt);cp.textContent='Copiée'}catch(e){cp.textContent='Échec'}});
  const b=el('button','go','Lancer');b.disabled=!api;b.title=api?'Ouvre Claude Code dans le projet':'Lance « twincode serve » pour activer';b.addEventListener('click',async()=>{b.disabled=true;b.textContent='Ouverture…';const r2=await fetch('/api/improve',{method:'POST',headers:{'Content-Type':'application/json','X-TwinCode':'1'},body:JSON.stringify({id:c.id})}).then(x=>x.json()).catch(()=>({ok:false}));b.textContent=r2.ok?'Ouvert':'Échec'});
  bx.append(cp,b);r.append(t,bx);nx.append(r)});if(!todoL.length)nx.append(el('p','pm','Tout est fait. Relance l\'analyse dans Améliorations pour en trouver d\'autres.'));g.append(nx);
 // langages
 const la=el('div','panel span6');la.append(el('h2',null,'Langages'),el('p','sub','Part des fichiers indexés, tous projets confondus'));const lt={};C.forEach(c=>Object.entries(c.languages).forEach(([k,n])=>lt[k]=(lt[k]||0)+n));const LT=Object.entries(lt).sort((a,b)=>b[1]-a[1]),ltot=LT.reduce((a,x)=>a+x[1],0)||1;
 const sb=el('div','lbar big');LT.forEach(([k,n])=>{const i=el('i');i.style.flex=n;i.style.background=LANGC[k]||'#999';i.title=k+' · '+Math.round(100*n/ltot)+' %';sb.append(i)});la.append(sb);const ll=el('div','llist');LT.forEach(([k,n])=>{const r=el('span');const d=el('i','dotlang');d.style.background=LANGC[k]||'#999';r.append(d,document.createTextNode(k+' '),el('em',null,Math.round(100*n/ltot)+' %'));ll.append(r)});la.append(ll);g.append(la);
 // projets qui se ressemblent
 const cx=el('div','panel span6');cx.append(el('h2',null,'Projets qui se ressemblent'),el('p','sub','Connexions sémantiques entre deux projets'));const pm=Math.max(1,...D.pairs.map(p=>p[2]));
 D.pairs.slice(0,6).forEach(([a,b,n])=>{const r=el('div','prow');r.style.gridTemplateColumns='minmax(0,1fr) 90px 44px';r.append(el('div','pn',a+' ↔ '+b));const m=el('div','meter');const i=el('i');i.style.width=(100*n/pm)+'%';m.append(i);r.append(m,el('span','num',fmt(n)));r.title=n+' connexions';r.addEventListener('click',()=>show('graphe'));cx.append(r)});
 if(!D.pairs.length)cx.append(el('p','pm','Aucune pour l\'instant.'));g.append(cx);
 w.append(g)}
function agoT(t){const m=Math.round((Date.now()-t)/6e4);return m<2?'à l\'instant':m<60?'il y a '+m+' min':m<1440?'il y a '+Math.round(m/60)+' h':'il y a '+Math.round(m/1440)+' j'}
// --- palette ⌘K
const pal=$('pal'),palq=$('palq'),pall=$('pall');let palSel=0,palItems=[];
function openPal(){pal.classList.add('on');palq.value='';palRender();palq.focus()}function closePal(){pal.classList.remove('on')}
function palRender(){const q=palq.value.trim().toLowerCase();const secs=views.map(v=>({t:document.querySelector('nav [data-v='+v+']').textContent.replace(/\d+$/,'').trim(),s:'section',go:()=>show(v)}));
 const projs=[...new Set(D.symbols.map(s=>s.p))].map(p=>({t:p,s:'circuit du projet',go:()=>{show('circuits');$('circ').value=p;loadCircuit()}}));
 let res=[...secs,...projs].filter(x=>!q||x.t.toLowerCase().includes(q));
 if(q.length>=2)res=res.concat(lexical(q,'').slice(0,8).map(({s})=>({t:s.n,s:s.p+' · '+s.f+':'+s.l,go:()=>{show('recherche');$('q').value=q;search()}})),[{t:'Recherche complète : « '+palq.value+' »',s:'Entrée',go:()=>{show('recherche');$('q').value=palq.value;search()}}]);
 palItems=res.slice(0,14);palSel=0;pall.replaceChildren(...palItems.map((x,i)=>{const li=el('li');li.setAttribute('role','option');li.setAttribute('aria-selected',i===palSel);li.append(el('span',null,x.t),el('small',null,x.s));li.addEventListener('click',()=>{closePal();x.go()});return li}))}
palq.addEventListener('input',palRender);palq.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();palSel=(palSel+(e.key==='ArrowDown'?1:-1)+palItems.length)%palItems.length;[...pall.children].forEach((li,i)=>li.setAttribute('aria-selected',i===palSel))}
 if(e.key==='Enter'&&palItems[palSel]){closePal();palItems[palSel].go()}if(e.key==='Escape')closePal()});
pal.addEventListener('click',e=>{if(e.target===pal)closePal()});
document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();pal.classList.contains('on')?closePal():openPal()}});
__LEGO_JS__
__PROJ_JS__
__ARCHI_JS__
lego();
// --- démarrage
fetch('/api/ping').then(r=>{if(r.ok){api=true;$('mode').textContent='Serveur local · recherche neuronale ('+(D.meta.embedder.model||D.meta.embedder.backend)+')'}}).catch(()=>{}).finally(()=>{if(!api)$('mode').textContent='Fichier statique · recherche par mots';imps();suivi()});
if(location.hash==='#boutons'||location.hash==='#atelier'){show('styles');lego(true)}else show(views.includes(location.hash.slice(1))?location.hash.slice(1):'suivi');
</script></body></html>"""


def render(root: Path, ix: Index) -> str:
    data = json.dumps(collect(root, ix), ensure_ascii=False).replace("</", "<\\/")
    assets = Path(__file__).parent / "assets"
    return (TEMPLATE.replace("__LEGO_CSS__", (assets / "lego.css").read_text())
            .replace("__LEGO_JS__", (assets / "lego.js").read_text())
            .replace("__PROJ_CSS__", (assets / "projets.css").read_text())
            .replace("__PROJ_JS__", (assets / "projets.js").read_text())
            .replace("__ARCHI_CSS__", (assets / "archi.css").read_text())
            .replace("__ARCHI_JS__", (assets / "archi.js").read_text())
            .replace("__DATA__", data))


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

    def _host_ok(self) -> bool:
        """Protège du « DNS rebinding » : un site tiers dont le nom pointe vers 127.0.0.1 arrive avec
        son propre nom dans l'en-tête Host. Seuls localhost et 127.0.0.1 sont acceptés."""
        host = (self.headers.get("Host") or "").strip().lower()
        name = host.rsplit(":", 1)[0] if not host.startswith("[") else host.split("]")[0] + "]"
        return name in ("127.0.0.1", "localhost", "[::1]")

    def _refuse(self):
        return self._json({"ok": False, "error": "hôte refusé"}, 403)

    def do_HEAD(self):
        if not self._host_ok():
            return self._refuse()
        return super().do_HEAD()

    def do_GET(self):
        if not self._host_ok():
            return self._refuse()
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
        if u.path == "/api/reindex":
            return self._json(dict(REINDEX))
        if u.path == "/api/improve":
            return self._json({"ok": False, "error": "POST attendu"}, 405)
        if u.path in ("/", ""):
            self.path = "/app.html"
        return super().do_GET()


    def do_POST(self):
        if not self._host_ok():
            return self._refuse()
        route = urlparse(self.path).path
        if route not in ("/api/improve", "/api/analyse", "/api/exclude", "/api/reindex"):
            return self._json({"ok": False, "error": "inconnu"}, 404)
        # En-tête personnalisé : un autre site ne peut pas l'envoyer sans pré-vérification CORS, que ce serveur refuse.
        if self.headers.get("X-TwinCode") != "1":
            return self._json({"ok": False, "error": "requête refusée"}, 403)
        if route == "/api/reindex":
            return self._json(start_reindex(Path(self.directory).parent))
        if route == "/api/exclude":  # {"exclude": {"nom": true|false, ...}} : écrit dans twincode.toml
            from . import config as cfgmod
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
                wanted = dict(body.get("exclude") or {})
            except (ValueError, TypeError):
                return self._json({"ok": False, "error": "JSON invalide"}, 400)
            root = Path(self.directory).parent
            with self.lock:
                known = {p.name for p in cfgmod.load(root)[1] if not p.reference}
                bad = [n for n in wanted if n not in known]
                if bad:
                    return self._json({"ok": False, "error": "projet inconnu : " + ", ".join(bad)}, 404)
                for n, ex in wanted.items():
                    cfgmod.set_excluded(root, n, bool(ex))
            return self._json({"ok": True, "hub": _hub(root)})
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


REINDEX = {"running": False, "done": False, "error": ""}


def start_reindex(root: Path) -> dict:
    """Réindexe en arrière-plan (sans synchroniser les dépôts), puis recharge l'index et les pages."""
    if REINDEX["running"]:
        return {"ok": False, "error": "une indexation est déjà en cours"}
    REINDEX.update(running=True, done=False, error="")

    def run():
        from argparse import Namespace
        from .index import build
        from .report import candidates
        from . import cli
        try:
            build(root, log=lambda *a: None)
            ix = Index(root)
            ix.embedder()
            a = Namespace(home=str(root), all=True, refs=False, out=None, project=None)
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                cli.cmd_graph(a)
            with _Handler.lock:
                _Handler.ix = ix
                _Handler.cands = {c["id"]: c for c in candidates(ix)}
                (root / "reports" / "app.html").write_text(render(root, ix))
            REINDEX.update(running=False, done=True)
        except BaseException as e:  # SystemExit compris (hub vide)
            REINDEX.update(running=False, done=False, error=str(e) or type(e).__name__)

    threading.Thread(target=run, daemon=True).start()
    return {"ok": True}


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
    print(f"TwinCode est ouvert sur {url}  (Ctrl+C pour arrêter)")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêté.")
