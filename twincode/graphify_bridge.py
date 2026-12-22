"""Pont avec graphify (https://github.com/Graphify-Labs/graphify).

graphify construit, par projet et sans LLM, un graphe de structure précis
(appels, imports, héritage, sous-systèmes) grâce à tree-sitter. TwinCode s'en sert
comme moteur de structure, puis ajoute par-dessus ses connexions sémantiques
entre projets. Le résultat est exporté au format graphify dans
`data/twincode-graph.json`, donc `graphify query/path/explain --graph data/twincode-graph.json`
parcourt aussi les « connexions neuronales » entre tes projets.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

STRUCT_RELATIONS = {"calls", "uses", "inherits", "implements", "mixes_in", "references", "method", "instantiates"}


def available() -> bool:
    return shutil.which("graphify") is not None


def run(project_dir: Path, log=print) -> Path | None:
    """Lance `graphify update` (sans LLM) et renvoie le chemin de graph.json."""
    r = subprocess.run(["graphify", "update", ".", "--force"], cwd=project_dir,
                       capture_output=True, text=True, timeout=1800)
    g = project_dir / "graphify-out" / "graph.json"
    if r.returncode != 0 or not g.exists():
        log(f"     graphify a échoué : {(r.stderr or r.stdout).strip()[-200:]}")
        return None
    return g


def _line(loc: str | None) -> int | None:
    m = re.match(r"L(\d+)", loc or "")
    return int(m.group(1)) if m else None


def _clean(label: str) -> str:
    return label.strip().lstrip(".").removesuffix("()").split(".")[-1]


def map_nodes(graph: dict, symbols: list[dict], idx: list[int]) -> dict[str, int]:
    """Associe chaque nœud graphify au symbole TwinCode qui le contient (même fichier, même ligne)."""
    by_file = defaultdict(list)
    for i in idx:
        s = symbols[i]
        by_file[s["file"]].append(i)
    out = {}
    for n in graph["nodes"]:
        f, ln = n.get("source_file"), _line(n.get("source_location"))
        if not f or ln is None or f not in by_file:
            continue
        name = _clean(n.get("label", ""))
        cands = [i for i in by_file[f] if symbols[i]["start"] <= ln <= symbols[i]["end"]]
        if not cands:
            continue
        named = [i for i in cands if symbols[i]["name"] == name]
        pool = named or cands
        out[n["id"]] = min(pool, key=lambda i: symbols[i]["lines"])
    return out


def structure_edges(graph: dict, nodemap: dict[str, int]) -> list[tuple[int, int, str]]:
    seen, edges = set(), []
    for l in graph.get("links", []):
        rel = l.get("relation", "")
        if rel not in STRUCT_RELATIONS:
            continue
        a, b = nodemap.get(l["source"]), nodemap.get(l["target"])
        if a is None or b is None or a == b or (a, b, rel) in seen:
            continue
        seen.add((a, b, rel))
        edges.append((a, b, rel))
    return edges


def communities(graph: dict, nodemap: dict[str, int]) -> dict[int, str]:
    out = {}
    for n in graph["nodes"]:
        i = nodemap.get(n["id"])
        if i is not None and i not in out and n.get("community_name"):
            out[i] = str(n["community_name"])
    return out


def export(root: Path, graphs: dict[str, Path], symbols: list[dict],
           nodemaps: dict[str, dict[str, int]], semantic: list, log=print) -> Path | None:
    """Fusionne les graphes graphify et y injecte les connexions sémantiques de TwinCode."""
    out = root / "data" / "twincode-graph.json"
    if len(graphs) == 1:
        # merge-graphs demande au moins deux graphes : on préfixe nous-mêmes, au même format
        (proj, path), = graphs.items()
        g = json.loads(path.read_text())
        for n in g["nodes"]:
            n["repo"], n["local_id"], n["id"] = proj, n["id"], f"{proj}::{n['id']}"
        for e in g.get("links", []):
            e["source"], e["target"] = f"{proj}::{e['source']}", f"{proj}::{e['target']}"
    elif graphs:
        merged = root / "data" / "graphify-merged.json"
        r = subprocess.run(["graphify", "merge-graphs", *map(str, graphs.values()), "--out", str(merged)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            log(f"  merge-graphs a échoué : {r.stderr.strip()[-200:]}")
            return None
        g = json.loads(merged.read_text())
        # merge-graphs préfixe les ids par le nom du dossier : on le ramène au nom du projet
        dir_to_proj = {p.parent.parent.name: name for name, p in graphs.items()}
        for n in g["nodes"]:
            n["repo"] = dir_to_proj.get(n.get("repo"), n.get("repo"))
    else:
        g = {"directed": True, "multigraph": False, "graph": {"schema_version": 1}, "nodes": [], "links": []}

    sym_to_node = {}
    for proj, nm in nodemaps.items():
        for nid, i in nm.items():
            gid = f"{proj}::{nid}"
            if i not in sym_to_node:
                sym_to_node[i] = gid
    existing = {n["id"] for n in g["nodes"]}
    for k, v in list(sym_to_node.items()):
        if v not in existing:  # id fusionné différent : on retrouve par local_id
            for n in g["nodes"]:
                if n.get("local_id") == v.split("::", 1)[1] and n.get("repo") == v.split("::", 1)[0]:
                    sym_to_node[k] = n["id"]
                    break

    def node_for(i):
        if i in sym_to_node:
            return sym_to_node[i]
        s = symbols[i]
        nid = f"{s['project']}::twincode:{s['file']}:{s['qualname']}@{s['start']}"
        g["nodes"].append({"id": nid, "label": s["qualname"] + ("()" if s["kind"] != "class" else ""),
                           "file_type": "code", "source_file": s["file"], "source_location": f"L{s['start']}",
                           "repo": s["project"], "_origin": "twincode", "community_name": s.get("community", "")})
        sym_to_node[i] = nid
        return nid

    added = 0
    for a, b, w in semantic:
        g["links"].append({"source": node_for(a), "target": node_for(b), "relation": "semantically_similar_to",
                           "confidence": "INFERRED", "confidence_score": w, "weight": w, "_origin": "twincode",
                           "cross_project": symbols[a]["project"] != symbols[b]["project"]})
        added += 1
    g.setdefault("graph", {})["twincode"] = {"semantic_edges": added}
    out.write_text(json.dumps(g, ensure_ascii=False))
    log(f"  graphe graphify + TwinCode : {len(g['nodes'])} nœuds, {len(g['links'])} liens -> {out.relative_to(root)}")
    return out
