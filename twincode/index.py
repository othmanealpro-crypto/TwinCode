"""Construit et interroge l'index : symboles, liens d'appel, liens sémantiques."""
from __future__ import annotations

import hashlib
import json
import pickle
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import config as cfgmod
from .embed import make_embedder, symbol_text, LSAEmbedder
from .extract import extract_project

DATA = "data"


def workdir(root: Path) -> Path:
    return root / "workspace"


def sync(root: Path, projects, only: str | None = None, log=print) -> None:
    """Clone ou met à jour chaque dépôt dans workspace/."""
    wd = workdir(root)
    wd.mkdir(exist_ok=True)
    for p in projects:
        if only and p.name != only:
            continue
        if p.path:
            continue
        url = p.clone_url()
        if not url:
            continue
        dest = wd / ("refs" if p.reference else "") / p.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if (dest / ".git").exists():
            r = subprocess.run(["git", "-C", str(dest), "pull", "-q", "--ff-only"],
                               capture_output=True, text=True)
        else:
            cmd = ["git", "clone", "-q", "--depth", "1"]
            if p.branch:
                cmd += ["-b", p.branch]
            r = subprocess.run(cmd + [url, str(dest)], capture_output=True, text=True,
                               env={"GIT_LFS_SKIP_SMUDGE": "1", **__import__("os").environ})
        log(f"  {'ok ' if r.returncode == 0 else 'ERR'} {p.name}" +
            ("" if r.returncode == 0 else f" : {r.stderr.strip()[:200]}"))


def project_root(root: Path, p) -> Path:
    if p.path:
        return Path(p.path).expanduser()
    return workdir(root) / ("refs" if p.reference else "") / p.name


_TEST_RE = __import__("re").compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$|Tests?\.\w+$")


def _is_test(path: str) -> bool:
    return bool(_TEST_RE.search(path))


def _top(block: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Les n plus grandes valeurs de chaque ligne, triées, sans trier toute la ligne."""
    n = min(n, block.shape[1])
    part = np.argpartition(-block, n - 1, axis=1)[:, :n]
    vals = np.take_along_axis(block, part, axis=1)
    order = np.argsort(-vals, axis=1, kind="stable")
    return np.take_along_axis(part, order, axis=1), np.take_along_axis(vals, order, axis=1)


def top_neighbors(vecs: np.ndarray, proj: np.ndarray, k: int, xk: int, block: int = 1024):
    """Plus proches voisins (tous projets) et jumeaux dans les autres projets, par blocs de lignes :
    la mémoire reste en block × N au lieu de N × N, même avec des dizaines de milliers de méthodes."""
    n = len(vecs)
    nn, nv = np.zeros((n, min(k, n)), int), np.zeros((n, min(k, n)), np.float32)
    xn, xv = np.zeros((n, min(xk, n)), int), np.zeros((n, min(xk, n)), np.float32)
    for s in range(0, n, block):
        e = min(n, s + block)
        sims = vecs[s:e] @ vecs.T
        sims[np.arange(e - s), np.arange(s, e)] = -1
        nn[s:e], nv[s:e] = _top(sims, nn.shape[1])
        sims[proj[s:e, None] == proj[None, :]] = -1
        xn[s:e], xv[s:e] = _top(sims, xn.shape[1])
    return nn, nv, xn, xv


def encode_cached(root: Path, emb, texts: list[str], log=print) -> np.ndarray:
    """Encode les textes en réutilisant les vecteurs déjà calculés avec le même modèle :
    une réindexation ne recalcule que les méthodes nouvelles ou modifiées. LSA n'a pas de cache
    (il est réentraîné sur tout le hub, en quelques secondes)."""
    if isinstance(emb, LSAEmbedder):
        return emb.encode(texts)
    st = emb.state()
    tag = hashlib.sha1(json.dumps(st, sort_keys=True).encode()).hexdigest()[:12]
    path = root / DATA / f"embcache-{tag}.npz"
    keys = [hashlib.sha1(t.encode()).hexdigest() for t in texts]
    cache = {}
    if path.exists():
        try:
            z = np.load(path)
            cache = dict(zip(z["keys"].tolist(), z["vecs"]))
        except Exception:
            cache = {}
    todo = [i for i, k in enumerate(keys) if k not in cache]
    if todo:
        new = emb.encode([texts[i] for i in todo])
        for i, v in zip(todo, new):
            cache[keys[i]] = v
    log(f"  embeddings : {len(texts) - len(todo)} repris du cache, {len(todo)} calculés")
    vecs = np.stack([cache[k] for k in keys]).astype(np.float32)
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, keys=np.array(keys), vecs=vecs)   # seulement les méthodes actuelles
    tmp.replace(path)
    return vecs


def build(root: Path, log=print) -> dict:
    settings, projects = cfgmod.load(root)
    symbols = []
    excluded = [p.name for p in projects if p.exclude]
    projects = [p for p in projects if not p.exclude]
    if excluded:
        log(f"  hors de l'index : {', '.join(excluded)}")
    mask = settings.get("privacy", {}).get("mask_secrets", True)
    for p in projects:
        pr = project_root(root, p)
        if not pr.exists():
            log(f"  -- {p.name} : introuvable ({pr}), lance `twincode sync`")
            continue
        syms = extract_project(p.name, pr, set(p.skip), mask)
        for s in syms:
            d = s.to_dict()
            d["reference"] = p.reference
            symbols.append(d)
        log(f"  {p.name:<22} {len(syms):>5} symboles" + ("  (référence)" if p.reference else ""))
    if not symbols:
        raise SystemExit("Aucun symbole trouvé. Vérifie twincode.toml puis lance `twincode sync`.")

    # Moteur de structure : graphify s'il est installé, sinon l'extracteur intégré
    use_gfy = settings.get("structure", {}).get("engine", "auto")
    graphs, nodemaps, gfy_edges = {}, {}, []
    if use_gfy in ("auto", "graphify"):
        from . import graphify_bridge as gb
        if gb.available():
            log("  graphify : graphe de structure par projet")
            in_place = settings.get("structure", {}).get("graphify_in_local_folders", False)
            for p in projects:
                pr = project_root(root, p)
                if not pr.exists() or (p.path and not in_place):
                    continue
                idx = [i for i, s in enumerate(symbols) if s["project"] == p.name]
                gpath = gb.run(pr, log)
                if not gpath:
                    continue
                g = json.loads(gpath.read_text())
                nm = gb.map_nodes(g, symbols, idx)
                graphs[p.name], nodemaps[p.name] = gpath, nm
                gfy_edges += gb.structure_edges(g, nm)
                for i, c in gb.communities(g, nm).items():
                    symbols[i]["community"] = c
                log(f"     {p.name:<22} {len(g['nodes'])} nœuds graphify, {len(nm)} reliés aux méthodes")
        elif use_gfy == "graphify":
            raise SystemExit("graphify introuvable : `pip install graphifyy`")

    texts = [symbol_text(s) for s in symbols]
    emb = make_embedder(settings["embeddings"]).fit(texts)
    log(f"  embeddings : {emb.state()}")
    vecs = encode_cached(root, emb, texts, log)

    # liens d'appel : résolution par nom, dans le même projet
    by_name = defaultdict(list)
    for i, s in enumerate(symbols):
        if s["kind"] != "class":
            by_name[(s["project"], s["name"])].append(i)
    # union : liens exacts de graphify + résolution par nom de l'extracteur intégré
    call_edges = [(a, b) for a, b, rel in gfy_edges if rel in ("calls", "instantiates", "uses", "references")]
    for i, s in enumerate(symbols):
        for c in s["calls"]:
            for j in by_name.get((s["project"], c), [])[:3]:
                if j != i:
                    call_edges.append((i, j))

    # liens sémantiques : k plus proches voisins au-dessus d'un seuil
    g = settings.get("graph", {})
    k, thr = int(g.get("neighbors", 6)), float(g.get("threshold", 0.55 if emb.name == "lsa" else 0.75))
    xk = int(g.get("cross_neighbors", 2))
    xthr = float(g.get("cross_threshold", 0.45 if emb.name == "lsa" else 0.7))
    proj = np.array([s["project"] for s in symbols])
    nn, nv, xn, xv = top_neighbors(vecs, proj, k, xk)
    topk = [set(r.tolist()) for r in nn]
    sem_edges = []
    for i in range(len(symbols)):
        if symbols[i]["kind"] == "class" or symbols[i]["lines"] < 2:
            continue
        for j, v in zip(nn[i], nv[i]):
            if v < thr or symbols[j]["kind"] == "class":
                continue
            if i < j or i not in topk[j]:
                sem_edges.append((int(i), int(j), round(float(v), 3)))
    # connexions inter-projets : pour chaque méthode, ses meilleurs jumeaux dans les AUTRES projets
    have = {(min(a, b), max(a, b)) for a, b, _ in sem_edges}
    for i in range(len(symbols)):
        if symbols[i]["kind"] == "class" or symbols[i]["lines"] < 3:
            continue
        for j, v in zip(xn[i], xv[i]):
            key = (min(i, int(j)), max(i, int(j)))
            if v >= xthr and symbols[j]["kind"] != "class" and key not in have:
                have.add(key)
                sem_edges.append((key[0], key[1], round(float(v), 3)))

    out = root / DATA
    out.mkdir(exist_ok=True)
    np.save(out / "vectors.npy", vecs)
    (out / "symbols.json").write_text(json.dumps(symbols, ensure_ascii=False))
    call_edges = sorted(set(call_edges))
    (out / "edges.json").write_text(json.dumps({"calls": call_edges, "semantic": sem_edges,
                                                "structure": gfy_edges}))
    if graphs or use_gfy == "auto":
        try:
            from . import graphify_bridge as gb
            if gb.available():
                gb.export(root, graphs, symbols, nodemaps, sem_edges, log)
        except Exception as e:  # l'export graphify ne doit jamais casser l'index
            log(f"  export graphify ignoré : {e}")
    meta = {"embedder": emb.state(), "count": len(symbols), "structure": "graphify" if graphs else "builtin",
            "projects": sorted({s["project"] for s in symbols})}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    if isinstance(emb, LSAEmbedder):
        with open(out / "lsa.pkl", "wb") as f:
            pickle.dump(emb, f)
    log(f"  {len(symbols)} symboles, {len(call_edges)} liens d'appel, {len(sem_edges)} connexions sémantiques")
    return meta


class Index:
    def __init__(self, root: Path):
        d = root / DATA
        if not (d / "symbols.json").exists():
            raise SystemExit("Index absent : lance `twincode index` d'abord.")
        self.root = root
        self.symbols = json.loads((d / "symbols.json").read_text())
        self.vecs = np.load(d / "vectors.npy")
        self.edges = json.loads((d / "edges.json").read_text())
        self.meta = json.loads((d / "meta.json").read_text())
        self._emb = None

    def embedder(self):
        if self._emb is None:
            st = self.meta["embedder"]
            if st["backend"] == "lsa":
                pkl = self.root / DATA / "lsa.pkl"
                try:
                    with open(pkl, "rb") as f:
                        self._emb = pickle.load(f)
                except Exception:  # absent ou illisible : LSA est déterministe, on le réentraîne
                    self._emb = LSAEmbedder(len(self.vecs[0])).fit([symbol_text(s) for s in self.symbols])
            else:
                settings, _ = cfgmod.load(self.root)
                e = dict(settings["embeddings"], backend=st["backend"])
                if "model" in st:
                    e[f"{st['backend']}_model"] = st["model"]
                self._emb = make_embedder(e)
        return self._emb

    def find(self, ref: str) -> list[int]:
        """Retrouve un symbole par id, qualname ou nom (insensible à la casse)."""
        r = ref.lower()
        exact = [i for i, s in enumerate(self.symbols) if s["id"].lower() == r]
        if exact:
            return exact
        q = [i for i, s in enumerate(self.symbols) if s["qualname"].lower() == r]
        if q:
            return q
        return [i for i, s in enumerate(self.symbols)
                if s["name"].lower() == r or s["qualname"].lower().endswith("." + r)]

    def _filter(self, i, project=None, lang=None, refs=True, exclude_project=None):
        s = self.symbols[i]
        if project and s["project"] != project:
            return False
        if exclude_project and s["project"] == exclude_project:
            return False
        if lang and s["lang"] != lang:
            return False
        if not refs and s.get("reference"):
            return False
        return True

    def search(self, query: str, k=10, **flt):
        from .lexique import expand
        query = expand(query)  # français -> anglais du code, en plus des mots d'origine
        qv = self.embedder().encode_query([query])[0]
        scores = self.vecs @ qv
        # petit bonus lexical si le nom contient un mot de la requête
        words = {w for w in query.lower().split() if len(w) > 3}
        for i, s in enumerate(self.symbols):
            name = s["qualname"].lower()
            if any(w in name for w in words):
                scores[i] += 0.08
            if _is_test(s["file"]):  # on cherche d'abord du code à réutiliser, pas ses tests
                scores[i] -= 0.06
        order = np.argsort(-scores)
        return [(int(i), float(scores[i])) for i in order if self._filter(i, **flt)][:k]

    def similar(self, i: int, k=10, **flt):
        scores = self.vecs @ self.vecs[i]
        order = np.argsort(-scores)
        return [(int(j), float(scores[j])) for j in order
                if j != i and self._filter(j, **flt)][:k]

    def callers(self, i):
        return [a for a, b in self.edges["calls"] if b == i]

    def callees(self, i):
        return [b for a, b in self.edges["calls"] if a == i]
