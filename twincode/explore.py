"""Trouve des dépôts GitHub publics qui utilisent les mêmes technologies que tes projets."""
from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

# fichier manifeste -> (langage GitHub, extracteur de dépendances)
MANIFESTS = {
    "requirements.txt": "Python", "pyproject.toml": "Python", "pom.xml": "Java",
    "build.gradle": "Java", "build.gradle.kts": "Kotlin", "pubspec.yaml": "Dart",
    "package.json": "JavaScript",
}
NOTABLE = {  # dépendance -> mot-clé de recherche (topic GitHub)
    "fastapi": "fastapi", "flask": "flask", "django": "django", "langchain": "langchain",
    "faiss": "faiss", "faiss-cpu": "faiss", "ollama": "ollama", "streamlit": "streamlit",
    "chromadb": "chromadb", "llama-index": "llamaindex", "pypdf": "pdf", "PyPDF2": "pdf",
    "spring-cloud-starter-netflix-eureka-server": "eureka", "spring-cloud-config-server": "spring-cloud-config",
    "spring-cloud-starter-gateway": "spring-cloud-gateway", "spring-boot-starter-thymeleaf": "thymeleaf",
    "spring-cloud-starter-openfeign": "openfeign", "spring-boot-starter-data-jpa": "spring-data-jpa",
    "spring-boot-starter-web": "spring-boot", "supabase_flutter": "supabase", "firebase_core": "firebase",
    "provider": "provider", "flutter_bloc": "bloc", "riverpod": "riverpod", "react": "react",
    "next": "nextjs", "vue": "vue", "svelte": "svelte", "tailwindcss": "tailwindcss", "three": "threejs",
    "gsap": "gsap", "express": "express", "@supabase/supabase-js": "supabase",
}


# dossiers de dépendances ou générés : leurs manifestes ne sont pas ceux du projet
SKIP_DIRS = {"node_modules", ".git", "build", "graphify-out", ".venv", "venv", "__pycache__",
             ".dart_tool", "Pods", ".gradle"}


# extension -> langage, pour les projets sans manifeste
EXT_LANG = {".py": "Python", ".java": "Java", ".kt": "Kotlin", ".dart": "Dart", ".js": "JavaScript",
            ".jsx": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript"}


def _walk(root: Path):
    """Un seul parcours du projet, sans descendre dans SKIP_DIRS :
    (manifestes trouvés, premier .html, nombre de fichiers par langage)."""
    found, html, exts = {mf: [] for mf in MANIFESTS}, None, {}
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for f in sorted(files):
            if f in found:
                found[f].append(Path(d) / f)
            elif html is None and f.endswith(".html"):
                html = Path(d) / f
            lang = EXT_LANG.get(os.path.splitext(f)[1])
            if lang:
                exts[lang] = exts.get(lang, 0) + 1
    return found, html, exts


def detect_stack(root: Path) -> dict:
    langs, deps = set(), set()
    found, html, exts = _walk(root)
    for mf, lang in MANIFESTS.items():
        for f in found[mf]:
            langs.add(lang)
            txt = f.read_text(errors="replace")
            if mf == "requirements.txt":
                deps |= {re.split(r"[<>=\[; ]", l.strip())[0] for l in txt.splitlines()
                         if l.strip() and not l.startswith("#")}
            elif mf == "pom.xml":
                deps |= set(re.findall(r"<artifactId>([^<]+)</artifactId>", txt))
            elif mf == "pubspec.yaml":
                deps |= set(re.findall(r"^\s{2}([a-z_0-9]+):", txt, re.M))
            elif mf == "package.json":
                try:
                    j = json.loads(txt)
                    deps |= set(j.get("dependencies", {})) | set(j.get("devDependencies", {}))
                except ValueError:
                    pass
            else:
                deps |= set(re.findall(r"[\"']([A-Za-z0-9_.\-]+)", txt))
    if not langs and exts:  # pas de manifeste : les langages qui font au moins 20 % des fichiers
        total = sum(exts.values())
        langs |= {l for l, n in exts.items() if n >= 0.2 * total}
    if not langs and html:
        langs.add("JavaScript" if "<script" in html.read_text(errors="replace") else "HTML")
    keywords = sorted({NOTABLE[d] for d in deps if d in NOTABLE})
    if "Dart" in langs:
        keywords = sorted(set(keywords) | {"flutter"})
    return {"languages": sorted(langs), "keywords": keywords, "deps": sorted(deps)[:80]}


def _gh_get(path: str) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    url = "https://api.github.com/" + path
    if token:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}",
                                                   "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    try:  # sinon, le CLI gh s'il est connecté
        out = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, text=True, check=True)
        return json.loads(out.stdout)
    except Exception:
        with urllib.request.urlopen(url, timeout=30) as r:  # anonyme, limité à 10 req/min
            return json.load(r)


def search_similar(stack: dict, per_query=5, min_stars=30) -> list[dict]:
    results, seen = [], set()
    lang = stack["languages"][0] if stack["languages"] else None
    queries = []
    kws = stack["keywords"]
    if len(kws) >= 2:
        queries.append(" ".join(kws[:3]))
    queries += kws[:4]
    if not queries and lang:
        queries.append(f"language:{lang}")
    for q in queries:
        full = q + (f" language:{lang}" if lang and "language:" not in q else "") + f" stars:>={min_stars}"
        path = "search/repositories?" + urllib.parse.urlencode(
            {"q": full, "sort": "stars", "order": "desc", "per_page": per_query})
        try:
            data = _gh_get(path)
        except Exception as e:
            results.append({"error": f"{q}: {e}"})
            continue
        for it in data.get("items", []):
            if it["full_name"] in seen:
                continue
            seen.add(it["full_name"])
            results.append({"repo": it["full_name"], "stars": it["stargazers_count"],
                            "language": it.get("language"), "description": (it.get("description") or "")[:160],
                            "topics": it.get("topics", [])[:6], "pushed_at": it.get("pushed_at", "")[:10],
                            "query": q})
    return results


def add_references(root: Path, repos: list[str], tags: list[str]) -> list[str]:
    f = root / "references.toml"
    existing = f.read_text() if f.exists() else "# Dépôts externes indexés pour s'en inspirer (ajoutés par `twincode explore --add`).\n"
    added = []
    for r in repos:
        name = "ref-" + r.replace("/", "__")
        if f'repo = "{r}"' in existing:
            continue
        existing += f'\n[[project]]\nname = "{name}"\nrepo = "{r}"\ntags = {json.dumps(tags)}\n'
        added.append(name)
    f.write_text(existing)
    return added
