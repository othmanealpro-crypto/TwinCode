"""Rapport d'amélioration : doublons entre projets, fonctions trop longues, code sans doc, points chauds."""
from __future__ import annotations

import datetime as dt
from collections import Counter, defaultdict

from .index import Index


def _loc(s):
    return f"`{s['project']}` · `{s['file']}:{s['start']}` · **{s['qualname']}**"


def build_report(ix: Index, long_lines=50, dup_thr=None, top=12) -> str:
    S = ix.symbols
    own = [i for i, s in enumerate(S) if not s.get("reference")]
    funcs = [i for i in own if S[i]["kind"] != "class"]
    backend = ix.meta["embedder"]["backend"]
    dup_thr = dup_thr or (0.80 if backend == "lsa" else 0.90)
    today = dt.date.today().isoformat()
    fr = lambda n: f"{n:,}".replace(",", "\u202f")  # milliers comme dans l'app (7 958)
    n_fn = sum(1 for i in own if S[i]["kind"] != "class")
    L = [f"# Rapport TwinCode du {today}", "",
         f"Index : {fr(n_fn)} méthodes et {fr(len(own) - n_fn)} classes dans "
         f"{len({S[i]['project'] for i in own})} projets (moteur d'embeddings : {backend}).", ""]

    # 1. Résumé par projet
    L += ["## Vue par projet", "", "| Projet | Langages | Fonctions | Sans doc | > %d lignes |" % long_lines,
          "|---|---|---|---|---|"]
    byp = defaultdict(list)
    for i in funcs:
        byp[S[i]["project"]].append(S[i])
    for p, ss in sorted(byp.items()):
        langs = ", ".join(f"{l}" for l, _ in Counter(s["lang"] for s in ss).most_common(3))
        nodoc = sum(1 for s in ss if not s["doc"])
        longf = sum(1 for s in ss if s["lines"] > long_lines)
        L.append(f"| {p} | {langs} | {len(ss)} | {nodoc} ({100*nodoc//max(1,len(ss))} %) | {longf} |")
    L.append("")

    # 2. Méthodes jumelles entre projets -> candidates à une bibliothèque commune
    pairs = []
    for a, b, w in ix.edges["semantic"]:
        sa, sb = S[a], S[b]
        if w >= dup_thr and sa["project"] != sb["project"] and not (sa.get("reference") or sb.get("reference")):
            pairs.append((w, a, b))
    pairs.sort(reverse=True)
    # projets miroirs (fork ou copie) : on les signale une fois au lieu de lister chaque méthode
    size = Counter(S[i]["project"] for i in funcs)
    twin = Counter(tuple(sorted((S[a]["project"], S[b]["project"]))) for w, a, b in pairs if w >= 0.99)
    mirrors = {pp for pp, n in twin.items() if n >= 0.5 * min(size[pp[0]], size[pp[1]])}
    pairs = [x for x in pairs if tuple(sorted((S[x[1]]["project"], S[x[2]]["project"]))) not in mirrors]
    L += ["## Méthodes jumelles entre projets", "",
          "Code très proche écrit plusieurs fois. Candidat à une fonction partagée ou à un module commun.", ""]
    for a_, b_ in sorted(mirrors):
        L.append(f"- **{a_}** et **{b_}** sont presque des copies ({twin[(a_, b_)]} méthodes identiques). "
                 "Garde un seul dépôt de référence, ou retire l'autre du hub.")
    L += [f"- {w:.2f} : {_loc(S[a])} ↔ {_loc(S[b])}" for w, a, b in pairs[:top]] or ["- Aucune."]
    L.append("")

    # 3. Doublons internes
    intra = sorted(((w, a, b) for a, b, w in ix.edges["semantic"]
                    if w >= dup_thr and S[a]["project"] == S[b]["project"] and not S[a].get("reference")
                    and S[a]["name"] != "build"), reverse=True)
    L += ["## Doublons à l'intérieur d'un projet", ""]
    L += [f"- {w:.2f} : {_loc(S[a])} ↔ `{S[b]['file']}:{S[b]['start']}` **{S[b]['qualname']}**"
          for w, a, b in intra[:top]] or ["- Aucun."]
    L.append("")

    # 4. Fonctions trop longues
    longs = sorted((i for i in funcs if S[i]["lines"] > long_lines), key=lambda i: -S[i]["lines"])
    L += [f"## Fonctions de plus de {long_lines} lignes (à découper)", ""]
    L += [f"- {S[i]['lines']} lignes : {_loc(S[i])}" for i in longs[:top]] or ["- Aucune."]
    L.append("")

    # 5. Points chauds : beaucoup appelés, sans doc
    fan_in = Counter(b for a, b in ix.edges["calls"])
    hot = [i for i, _ in fan_in.most_common(40) if i in set(funcs) and not S[i]["doc"]][:top]
    L += ["## Points chauds sans documentation", "",
          "Fonctions appelées à plusieurs endroits mais sans commentaire ni docstring.", ""]
    L += [f"- appelée {fan_in[i]} fois : {_loc(S[i])}" for i in hot] or ["- Aucun."]
    L.append("")

    # 6. Inspiration dans les dépôts de référence
    refs = [i for i, s in enumerate(S) if s.get("reference")]
    if refs:
        L += ["## Inspiration dans les dépôts de référence", "",
              "Tes méthodes les plus proches d'une implémentation trouvée dans un dépôt externe.", ""]
        best = []
        for i in funcs:
            if S[i]["lines"] < 5:
                continue
            sims = ix.vecs[refs] @ ix.vecs[i]
            j = int(sims.argmax())
            best.append((float(sims[j]), i, refs[j]))
        for w, i, j in sorted(best, reverse=True)[:top]:
            L.append(f"- {w:.2f} : {_loc(S[i])} ↔ référence {_loc(S[j])}")
        L.append("")

    L += ["## Comment s'en servir", "",
          "Dans Claude Code : « utilise le skill twincode et traite la première ligne du rapport ».",
          "Ou en ligne de commande : `twincode similar <nom>` puis `twincode show <nom>`.", ""]
    return "\n".join(L)


def candidates(ix: Index, long_lines=50, dup_thr=None, limit=300) -> list[dict]:
    """Améliorations possibles, sous forme de fiches lançables une par une."""
    S = ix.symbols
    backend = ix.meta["embedder"]["backend"]
    dup_thr = dup_thr or (0.80 if backend == "lsa" else 0.90)
    own = {i for i, s in enumerate(S) if not s.get("reference")}
    funcs = [i for i in own if S[i]["kind"] != "class"]
    out = []

    def add(kind, project, i, title, detail, prompt, score):
        s = S[i]
        out.append({"id": f"{kind}:{s['id']}", "kind": kind, "project": project, "file": s["file"],
                    "line": s["start"], "title": title, "detail": detail, "score": round(score, 3),
                    "prompt": prompt + "\n\nFais le plus petit changement qui règle le problème, sans changer "
                    "le comportement. Travaille sur une branche `twincode/<sujet-court>`, lance les tests ou la "
                    "compilation s'il y en a, montre-moi le diff et attends mon accord avant tout commit ou push."})

    # projets miroirs à ignorer pour les jumeaux entre projets
    size = Counter(S[i]["project"] for i in funcs)
    twin = Counter(tuple(sorted((S[a]["project"], S[b]["project"]))) for a, b, w in ix.edges["semantic"]
                   if w >= 0.99 and S[a]["project"] != S[b]["project"])
    mirrors = {pp for pp, n in twin.items() if n >= 0.5 * min(size[pp[0]], size[pp[1]])}

    for a, b, w in ix.edges["semantic"]:
        if a not in own or b not in own or w < dup_thr:
            continue
        sa, sb = S[a], S[b]
        if sa["name"] in ("build", "main", "dispose", "initState", "createState", "toString"):
            continue
        if sa["project"] == sb["project"]:
            add("doublon", sa["project"], a, f"Factoriser {sa['qualname']} et {sb['qualname']}",
                f"Similarité {w:.2f} avec {sb['file']}:{sb['start']}",
                f"Dans ce projet, `{sa['qualname']}` ({sa['file']}:{sa['start']}) et `{sb['qualname']}` "
                f"({sb['file']}:{sb['start']}) font presque la même chose (similarité {w:.2f}). "
                "Vérifie-le en lisant les deux, puis factorise-les en une seule fonction réutilisée aux deux endroits.", w)
        elif tuple(sorted((sa["project"], sb["project"]))) not in mirrors:
            add("jumeau", sa["project"], a, f"Comparer {sa['qualname']} avec {sb['project']}",
                f"Jumeau dans {sb['project']} : {sb['qualname']} ({w:.2f})",
                f"`{sa['qualname']}` ({sa['file']}:{sa['start']}) ressemble à `{sb['qualname']}` du projet "
                f"{sb['project']} ({sb['file']}:{sb['start']}, similarité {w:.2f}). Lance `twincode show \"{sb['id']}\"` "
                "pour lire l'autre version, compare les deux et reprends dans ce projet ce que l'autre fait mieux "
                "(gestion d'erreurs, clarté, performance). S'il n'y a rien à reprendre, dis-le et arrête-toi.", w * 0.9)

    for i in funcs:
        s = S[i]
        if s["lines"] > long_lines:
            add("découper", s["project"], i, f"Découper {s['qualname']}", f"{s['lines']} lignes",
                f"`{s['qualname']}` ({s['file']}:{s['start']}) fait {s['lines']} lignes. Découpe-la en fonctions "
                "ou widgets plus petits et bien nommés.", min(1.0, s["lines"] / 200))

    fan_in = Counter(b for a, b in ix.edges["calls"])
    for i, n in fan_in.items():
        if i in own and n >= 3 and not S[i]["doc"] and S[i]["kind"] != "class":
            s = S[i]
            add("documenter", s["project"], i, f"Documenter {s['qualname']}", f"Appelée {n} fois, sans documentation",
                f"`{s['qualname']}` ({s['file']}:{s['start']}) est appelée {n} fois mais n'a ni commentaire ni "
                "docstring. Ajoute une documentation courte : ce qu'elle fait, ses paramètres, ce qu'elle renvoie "
                "et ses cas limites.", min(1.0, n / 10))

    seen, uniq = set(), []
    for c in sorted(out, key=lambda c: -c["score"]):
        key = (c["kind"], frozenset((c["file"], c["title"])))
        if c["id"] in seen:
            continue
        seen.add(c["id"])
        uniq.append(c)
    return uniq[:limit]
