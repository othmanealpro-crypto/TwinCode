"""Mesure la qualité de la recherche sur un petit hub de dépôts publics.

    python tools/eval.py                         # moteur par défaut (auto)
    python tools/eval.py --backend lsa
    python tools/eval.py --backend fastembed --model BAAI/bge-small-en-v1.5
    python tools/eval.py --backend ollama --model nomic-embed-text

Le hub est créé dans /tmp/twincode-eval (dépôts clonés une fois). Score : réussite dans les 1 et
5 premiers résultats, et MRR (moyenne de 1/rang), en français et en anglais.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from twincode import config as cfgmod  # noqa: E402
from twincode.index import Index, build, sync  # noqa: E402


def setup(home: Path, backend: str, model: str | None) -> None:
    home.mkdir(parents=True, exist_ok=True)
    emb = [f'backend = "{backend}"']
    if model:
        emb.append(f'{"fastembed" if backend == "fastembed" else "ollama"}_model = "{model}"')
    (home / "twincode.toml").write_text("[settings.embeddings]\n" + "\n".join(emb) + "\n\n"
                                        + (HERE / "eval" / "hub.toml").read_text())
    _, projects = cfgmod.load(home)
    if not all((home / "workspace" / p.name).exists() for p in projects):
        sync(home, projects, log=lambda *a: None)
    build(home, log=lambda *a: None)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", default="/tmp/twincode-eval")
    ap.add_argument("--backend", default="auto", choices=["auto", "lsa", "fastembed", "ollama"])
    ap.add_argument("--model")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("-v", "--verbose", action="store_true", help="affiche le top 5 des requêtes ratées")
    a = ap.parse_args()
    home = Path(a.home)
    t = time.time()
    setup(home, a.backend, a.model)
    ix = Index(home)
    t_index = time.time() - t
    queries = tomllib.loads((HERE / "eval" / "queries.toml").read_text())["q"]
    rows, by_lang = [], {}
    t = time.time()
    for q in queries:
        res = ix.search(q["texte"], 20)
        names = [ix.symbols[i]["qualname"] for i, _ in res]
        rank = next((r + 1 for r, n in enumerate(names) if n in q["attendu"]), None)
        rows.append((q, rank, names))
        by_lang.setdefault(q["langue"], []).append(rank)
    t_query = (time.time() - t) / len(queries)
    emb = ix.meta.get("embedder", {})
    print(f"Moteur : {emb.get('backend')} {emb.get('model', '')}  ·  {len(ix.symbols)} méthodes  ·  "
          f"index {t_index:.0f} s  ·  {t_query * 1000:.0f} ms par requête\n")
    for q, rank, names in rows:
        mark = "ok " if rank and rank <= a.k else "-- "
        print(f"  {mark}{rank or '>20':>3}  [{q['langue']}] {q['texte']}")
        if a.verbose and not (rank and rank <= a.k):
            print("          " + " · ".join(names[:5]))

    def score(ranks):
        n = len(ranks)
        top1 = sum(1 for r in ranks if r == 1)
        topk = sum(1 for r in ranks if r and r <= a.k)
        mrr = sum(1 / r for r in ranks if r) / n
        return f"top 1 {top1}/{n}  ·  top {a.k} {topk}/{n}  ·  MRR {mrr:.2f}"

    print()
    for lang, ranks in sorted(by_lang.items(), reverse=True):
        print(f"  {'français' if lang == 'fr' else 'anglais ':<9} {score(ranks)}")
    print(f"  {'total':<9} {score([r for _, r, _ in rows])}")


if __name__ == "__main__":
    main()
