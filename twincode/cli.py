"""Ligne de commande `twincode`. Lance `twincode -h` pour la liste des commandes."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import config as cfgmod
from .index import Index, build, sync


def _root(a) -> Path:
    return Path(a.home).expanduser().resolve() if a.home else cfgmod.home()


def _fmt(s, score=None):
    sc = f"{score:5.2f}  " if score is not None else ""
    ref = " [réf]" if s.get("reference") else ""
    return f"{sc}{s['project']}{ref} · {s['file']}:{s['start']}  {s['qualname']}  ({s['lines']} l.)"


def _pick(ix: Index, ref: str) -> int:
    hits = ix.find(ref)
    if not hits:
        sys.exit(f"Symbole introuvable : {ref}. Essaie `twincode search \"{ref}\"`.")
    if len(hits) > 1:
        print(f"{len(hits)} symboles portent ce nom, j'utilise le premier. Précise avec l'id :", file=sys.stderr)
        for i in hits[:8]:
            print("   ", ix.symbols[i]["id"], file=sys.stderr)
    return hits[0]


def cmd_sync(a):
    root = _root(a)
    _, projects = cfgmod.load(root)
    print("Synchronisation des dépôts :")
    sync(root, projects, a.project)


def cmd_index(a):
    root = _root(a)
    if not a.no_sync:
        cmd_sync(a)
    print("Indexation :")
    build(root)


def cmd_search(a):
    ix = Index(_root(a))
    res = ix.search(a.query, a.k, project=a.project, lang=a.lang, refs=not a.no_refs)
    if a.json:
        print(json.dumps([dict(ix.symbols[i], score=s, code=None) for i, s in res], ensure_ascii=False, indent=1))
        return
    for i, s in res:
        print(_fmt(ix.symbols[i], s))


def cmd_similar(a):
    ix = Index(_root(a))
    i = _pick(ix, a.symbol)
    print("Pour :", _fmt(ix.symbols[i]))
    res = ix.similar(i, a.k, refs=not a.no_refs,
                     exclude_project=ix.symbols[i]["project"] if a.other_projects else None)
    for j, s in res:
        print(_fmt(ix.symbols[j], s))


def cmd_show(a):
    ix = Index(_root(a))
    i = _pick(ix, a.symbol)
    s = ix.symbols[i]
    print(_fmt(s))
    print(s["signature"])
    if s["doc"]:
        print("doc :", s["doc"])
    print("-" * 60)
    print(s["code"])
    print("-" * 60)
    for label, ids in (("appelle", ix.callees(i)), ("appelée par", ix.callers(i))):
        if ids:
            print(f"{label} :")
            for j in ids[:15]:
                print("   ", _fmt(ix.symbols[j]))
    sem = sorted([(b if a_ == i else a_, w) for a_, b, w in ix.edges["semantic"] if i in (a_, b)], key=lambda x: -x[1])
    if sem:
        print("connexions sémantiques :")
        for j, w in sem[:10]:
            print("   ", _fmt(ix.symbols[j], w))


def cmd_links(a):
    ix = Index(_root(a))
    S = ix.symbols
    rows = []
    for x, y, w in ix.edges["semantic"]:
        if a.cross and S[x]["project"] == S[y]["project"]:
            continue
        if a.project and a.project not in (S[x]["project"], S[y]["project"]):
            continue
        rows.append((w, x, y))
    for w, x, y in sorted(rows, reverse=True)[:a.k]:
        print(f"{w:.2f}  {S[x]['project']}:{S[x]['qualname']}  <->  {S[y]['project']}:{S[y]['qualname']}")


def cmd_report(a):
    from .report import build_report
    root = _root(a)
    md = build_report(Index(root))
    out = root / "reports"
    out.mkdir(exist_ok=True)
    (out / "latest.md").write_text(md)
    print(md if not a.quiet else f"Rapport écrit dans {out / 'latest.md'}")


def cmd_graph(a):
    from .viz import render
    root = _root(a)
    ix = Index(root)
    out = Path(a.out) if a.out else root / "reports" / "graph.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    if a.project:
        out = Path(a.out) if a.out else root / "reports" / "circuits" / f"{a.project}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(ix, include_refs=a.refs, mode="circuit", project=a.project))
        print(f"Circuit de {a.project} écrit dans {out}")
        return
    out.write_text(render(ix, include_refs=a.refs))
    print(f"Graphe écrit dans {out}")
    if a.all:  # une page par projet, en plus de la vue globale
        cdir = root / "reports" / "circuits"
        cdir.mkdir(parents=True, exist_ok=True)
        for p in sorted({s["project"] for s in ix.symbols if not s.get("reference")}):
            (cdir / f"{p}.html").write_text(render(ix, include_refs=a.refs, mode="circuit", project=p))
        print(f"Circuits par projet écrits dans {cdir}")
        cmd_dashboard(a)
        cmd_app(a)


def cmd_dashboard(a):
    from .dashboard import render
    root = _root(a)
    out = root / "reports" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(root, Index(root)))
    print(f"Tableau de bord écrit dans {out}")


def cmd_app(a):
    from .app import render
    root = _root(a)
    out = root / "reports" / "app.html"
    out.write_text(render(root, Index(root)))
    print(f"Application écrite dans {out}")


def cmd_serve(a):
    from .app import serve
    root = _root(a)
    if not (root / "reports" / "index.html").exists() or a.refresh:
        a.out, a.refs, a.project, a.all = None, False, None, True
        cmd_graph(a)
    serve(root, a.port, not a.no_open)


def cmd_stack(a):
    from .explore import detect_stack
    root = _root(a)
    target = Path(a.path).resolve() if a.path else None
    if target is None and a.project:
        from .index import project_root
        _, projects = cfgmod.load(root)
        p = next((p for p in projects if p.name == a.project), None)
        if not p:
            sys.exit(f"Projet inconnu : {a.project}")
        target = project_root(root, p)
    print(json.dumps(detect_stack(target or Path.cwd()), indent=2, ensure_ascii=False))


def cmd_archi(a):
    from .architecture import analyse_all, to_markdown
    root = _root(a)
    res = analyse_all(root)
    if not res:
        sys.exit("Aucun projet à analyser. Ajoute-en un avec `twincode add <dossier|owner/repo>`, "
                 "ou lance `twincode sync` si tes dépôts ne sont pas encore clonés.")
    if a.project:
        if a.project not in res:
            sys.exit(f"Projet inconnu ou introuvable : {a.project}")
        print(to_markdown(res[a.project]))
        return
    for name, r in sorted(res.items(), key=lambda x: -x[1]["counts"]["links"]):
        c = r["counts"]
        print(f"{name:<28} {r['kind']:<24} interface {c['ui']:>3}  routes {c['routes']:>3}  tables {c['tables']:>3}  liaisons {c['links']:>4}")


def cmd_explore(a):
    from .explore import detect_stack, search_similar, add_references
    from .index import project_root
    root = _root(a)
    _, projects = cfgmod.load(root)
    targets = [p for p in projects if not p.reference and (not a.project or p.name == a.project)]
    found = []
    for p in targets:
        pr = project_root(root, p)
        if not pr.exists():
            continue
        st = detect_stack(pr)
        if a.keywords:
            st["keywords"] = a.keywords.split(",")
        elif not st["keywords"] and p.tags:
            st["keywords"] = [t for t in p.tags if t.lower() not in {x.lower() for x in st["languages"]}][:3]
        print(f"\n## {p.name} : {', '.join(st['languages']) or '?'} · {', '.join(st['keywords']) or 'pas de mot-clé'}")
        res = search_similar(st, per_query=a.k, min_stars=a.min_stars)
        for r in res:
            if "error" in r:
                print("   erreur :", r["error"])
                continue
            print(f"   ★{r['stars']:>6}  {r['repo']:<45} {r['description'][:70]}")
            found.append((p.name, r))
    if a.add and found:
        picked = [r["repo"] for _, r in sorted(found, key=lambda x: -x[1]["stars"])][:a.add]
        added = add_references(root, picked, ["reference"])
        print(f"\nAjoutés à references.toml : {', '.join(added) or 'déjà présents'}")
        print("Lance `twincode index` pour les cloner et les relier à tes méthodes.")


def _git(path: Path, *args) -> str:
    r = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def cmd_status(a):
    """Dit si le dossier courant (ou --path) est déjà dans le hub. Utilisé par le skill."""
    root = _root(a)
    _, projects = cfgmod.load(root)
    here = Path(a.path or ".").resolve()
    top = Path(_git(here, "rev-parse", "--show-toplevel") or here)
    remote = _git(top, "config", "--get", "remote.origin.url")
    slug = ""
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", remote)
    if m:
        slug = m.group(1)
    match = None
    for p in projects:
        if (p.repo and slug and p.repo.lower().rstrip("/").removesuffix(".git").endswith(slug.lower())) or \
           (p.path and Path(p.path).expanduser().resolve() == top):
            match = p.name
    out = {"hub": str(root), "folder": str(top), "remote": remote, "github": slug,
           "in_hub": bool(match), "project": match,
           "suggested_name": match or (slug.split("/")[-1] if slug else top.name)}
    print(json.dumps(out, indent=2, ensure_ascii=False))


def cmd_add(a):
    """Ajoute un projet à twincode.toml (le skill demande confirmation avant)."""
    root = _root(a)
    _, projects = cfgmod.load(root)
    target = a.target
    tpath = Path(target).expanduser()
    entry = {}
    if tpath.exists():
        top = Path(_git(tpath.resolve(), "rev-parse", "--show-toplevel") or tpath.resolve())
        remote = _git(top, "config", "--get", "remote.origin.url")
        m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", remote)
        name = a.name or (m.group(1).split("/")[-1] if m else top.name)
        if m and not a.local:
            entry = {"name": name, "repo": m.group(1)}
        else:
            entry = {"name": name, "path": str(top)}
    elif re.fullmatch(r"[\w.-]+/[\w.-]+", target) or "://" in target:
        name = a.name or target.rstrip("/").split("/")[-1].removesuffix(".git")
        entry = {"name": name, "repo": target}
    else:
        sys.exit(f"Ni dossier ni dépôt : {target}")
    if any(p.name == entry["name"] for p in projects):
        print(f"{entry['name']} est déjà dans le hub.")
        return
    block = "\n[[project]]\n" + "".join(f'{k} = "{v}"\n' for k, v in entry.items())
    if a.tags:
        block += f"tags = {json.dumps(a.tags.split(','))}\n"
    cfg = cfgmod.config_file(root)
    if not cfg.exists() and (root / "twincode.example.toml").exists():
        cfg.write_text((root / "twincode.example.toml").read_text())
    with open(cfg, "a") as f:
        f.write(block)
    print(f"Ajouté : {entry}")
    if not a.no_index:
        a.project, a.no_sync = entry["name"], False
        _, projects = cfgmod.load(root)
        sync(root, projects, entry["name"])
        build(root)


def cmd_exclude(a, excluded=True):
    """Garde un projet dans twincode.toml mais hors de l'index (ou l'y remet)."""
    root = _root(a)
    known = [p.name for p in cfgmod.load(root)[1] if not p.reference]
    for name in a.names:
        if name not in known:
            sys.exit(f"Projet inconnu : {name}. Projets du hub : {', '.join(known)}")
        cfgmod.set_excluded(root, name, excluded)
        print(f"{name} : {'hors de l’index' if excluded else 'remis dans l’index'}")
    print("Relance `twincode index --no-sync` pour appliquer.")


def cmd_styles(a):
    root = _root(a)
    from .app import _styles_dir
    sd = _styles_dir(root)
    files = sorted(sd.glob("*.md"))
    files = [f for f in files if f.name not in ("README.md", "INDEX.md", "boutons.md")]
    if a.name:
        f = sd / f"{a.name}.md"
        if not f.exists():
            cand = [x for x in files if a.name.lower() in x.stem]
            if not cand:
                sys.exit(f"Style inconnu : {a.name}")
            f = cand[0]
        print(f.read_text())
        return
    for f in files:
        head = f.read_text().split("---")
        meta = {}
        if len(head) > 2:
            for line in head[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
        if a.query and a.query.lower() not in f.read_text().lower():
            continue
        print(f"{f.stem:<26} [{meta.get('niche', '?'):<6}] {meta.get('summary', '')}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="twincode", description="Hub de connaissance de tes projets")
    ap.add_argument("--home", help="dossier du hub (sinon $TWINCODE_HOME ou le dossier courant)")
    sp = ap.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("sync", help="cloner / mettre à jour les dépôts");
    s.add_argument("project", nargs="?"); s.set_defaults(f=cmd_sync)
    s = sp.add_parser("index", help="synchroniser puis indexer tous les projets")
    s.add_argument("--no-sync", action="store_true"); s.add_argument("--project"); s.set_defaults(f=cmd_index)
    s = sp.add_parser("search", help="recherche en langage naturel")
    s.add_argument("query"); s.add_argument("-k", type=int, default=10); s.add_argument("--project")
    s.add_argument("--lang"); s.add_argument("--no-refs", action="store_true"); s.add_argument("--json", action="store_true")
    s.set_defaults(f=cmd_search)
    s = sp.add_parser("similar", help="méthodes proches d'une méthode donnée")
    s.add_argument("symbol"); s.add_argument("-k", type=int, default=10)
    s.add_argument("--other-projects", action="store_true", help="seulement dans les autres projets")
    s.add_argument("--no-refs", action="store_true"); s.set_defaults(f=cmd_similar)
    s = sp.add_parser("show", help="code, appels et connexions d'une méthode")
    s.add_argument("symbol"); s.set_defaults(f=cmd_show)
    s = sp.add_parser("links", help="les connexions sémantiques les plus fortes")
    s.add_argument("--cross", action="store_true", help="entre projets différents"); s.add_argument("--project")
    s.add_argument("-k", type=int, default=25); s.set_defaults(f=cmd_links)
    s = sp.add_parser("report", help="rapport d'amélioration (reports/latest.md)")
    s.add_argument("-q", "--quiet", action="store_true"); s.set_defaults(f=cmd_report)
    s = sp.add_parser("graph", help="graphe interactif HTML")
    s.add_argument("--out"); s.add_argument("--refs", action="store_true")
    s.add_argument("--project", help="circuit d'un seul projet")
    s.add_argument("--all", action="store_true", help="aussi une page de circuit par projet")
    s.set_defaults(f=cmd_graph)
    s = sp.add_parser("dashboard", help="tableau de bord HTML de tous les projets (reports/index.html)")
    s.set_defaults(f=cmd_dashboard)
    s = sp.add_parser("app", help="interface unique statique (reports/app.html)")
    s.set_defaults(f=cmd_app)
    s = sp.add_parser("serve", help="ouvrir l'interface unique avec la recherche neuronale")
    s.add_argument("--port", type=int, default=8765); s.add_argument("--no-open", action="store_true")
    s.add_argument("--refresh", action="store_true", help="régénérer graphe, circuits et tableau de bord avant")
    s.set_defaults(f=cmd_serve)
    s = sp.add_parser("stack", help="technologies détectées d'un projet")
    s.add_argument("--path"); s.add_argument("--project"); s.set_defaults(f=cmd_stack)
    s = sp.add_parser("archi", help="architecture d'un projet : interface, API, services, base (Markdown)")
    s.add_argument("project", nargs="?"); s.set_defaults(f=cmd_archi)
    s = sp.add_parser("explore", help="dépôts GitHub publics avec les mêmes technologies")
    s.add_argument("--project"); s.add_argument("--keywords", help="mots-clés séparés par des virgules")
    s.add_argument("-k", type=int, default=5); s.add_argument("--min-stars", type=int, default=30)
    s.add_argument("--add", type=int, default=0, help="ajouter les N meilleurs comme références à indexer")
    s.set_defaults(f=cmd_explore)
    s = sp.add_parser("status", help="le dossier courant est-il dans le hub ?")
    s.add_argument("--path"); s.set_defaults(f=cmd_status)
    s = sp.add_parser("add", help="ajouter un projet (dossier, owner/repo ou URL) et l'indexer")
    s.add_argument("target"); s.add_argument("--name"); s.add_argument("--tags")
    s.add_argument("--local", action="store_true", help="garder le chemin local même si un remote GitHub existe")
    s.add_argument("--no-index", action="store_true"); s.set_defaults(f=cmd_add)
    s = sp.add_parser("exclude", help="garder un projet dans la liste mais hors de l'index")
    s.add_argument("names", nargs="+", metavar="projet"); s.set_defaults(f=cmd_exclude)
    s = sp.add_parser("include", help="remettre un projet exclu dans l'index")
    s.add_argument("names", nargs="+", metavar="projet"); s.set_defaults(f=lambda a: cmd_exclude(a, False))
    s = sp.add_parser("styles", help="répertoire de styles frontend")
    s.add_argument("name", nargs="?"); s.add_argument("-q", "--query"); s.set_defaults(f=cmd_styles)

    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
