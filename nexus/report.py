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
    L = [f"# Rapport Nexus du {today}", "",
         f"Index : {len(own)} symboles dans {len({S[i]['project'] for i in own})} projets "
         f"(moteur d'embeddings : {backend}).", ""]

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
          "Dans Claude Code : « utilise le skill project-nexus et traite la première ligne du rapport ».",
          "Ou en ligne de commande : `nexus similar <nom>` puis `nexus show <nom>`.", ""]
    return "\n".join(L)
