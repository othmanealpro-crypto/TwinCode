"""Architecture de chaque projet : interface, API, services, accès aux données et base.

Analyse statique, sans exécuter le code et sans dépendance externe. Pour chaque projet on
repère les écrans et composants, les routes du backend, les services, les entités et les
tables, puis les liaisons entre eux (imports, appels HTTP, requêtes vers la base).

Chaque élément garde son fichier et sa ligne. Une liaison vaut « code » quand elle est
écrite telle quelle dans le code, et « déduit » quand elle vient d'un rapprochement
(chemin d'URL identique, nom de table tiré du nom de classe…).

Sécurité : on ne lit jamais les fichiers .env, les clés ni les secrets. Dans les fichiers de
configuration on ne garde que le type de base de données, jamais une URL ni un mot de passe.
On n'écrit rien dans les projets.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "build", "dist", "target", ".dart_tool", ".idea", "__pycache__",
    ".venv", "venv", "env", ".gradle", "Pods", "ios", "android", "macos", "windows", "linux",
    ".next", ".expo", "coverage", "vendor", "graphify-out", "workspace", ".svelte-kit", "out",
    "cache", "__cache__", "javadoc", "apidocs", "htmlcov", "site-packages", "migrations_backup",
}
CODE_EXT = {".py", ".java", ".kt", ".dart", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue", ".svelte", ".html", ".sql", ".prisma"}
MANIFESTS = {"package.json", "pubspec.yaml", "pom.xml", "build.gradle", "build.gradle.kts", "requirements.txt", "pyproject.toml"}
CONFIGS = {"application.properties", "application.yml", "application.yaml", "docker-compose.yml", "docker-compose.yaml", "settings.py"}
MAX_BYTES = 300_000
MAX_FILES = 4000

LAYERS = [("ui", "Interface"), ("api", "API"), ("service", "Services"), ("data", "Accès aux données"), ("db", "Base de données")]

# dépendance -> (nom affiché, catégorie)
DEPS = {
    # frontend
    "react": ("React", "front"), "react-native": ("React Native", "front"), "expo": ("Expo", "front"),
    "next": ("Next.js", "front"), "vue": ("Vue", "front"), "svelte": ("Svelte", "front"), "@angular/core": ("Angular", "front"),
    "expo-router": ("Expo Router", "front"), "react-router-dom": ("React Router", "front"), "tailwindcss": ("Tailwind", "front"),
    "zustand": ("Zustand", "front"), "redux": ("Redux", "front"), "@reduxjs/toolkit": ("Redux", "front"),
    "@tanstack/react-query": ("React Query", "front"), "axios": ("Axios", "front"),
    "flutter": ("Flutter", "front"), "provider": ("Provider", "front"), "flutter_bloc": ("Bloc", "front"),
    "flutter_riverpod": ("Riverpod", "front"), "riverpod": ("Riverpod", "front"), "get": ("GetX", "front"), "http": ("http", "front"), "dio": ("Dio", "front"),
    "streamlit": ("Streamlit", "front"), "gradio": ("Gradio", "front"),
    "spring-boot-starter-thymeleaf": ("Thymeleaf", "front"),
    # backend
    "express": ("Express", "back"), "fastify": ("Fastify", "back"), "@nestjs/core": ("NestJS", "back"),
    "fastapi": ("FastAPI", "back"), "flask": ("Flask", "back"), "django": ("Django", "back"), "Django": ("Django", "back"),
    "djangorestframework": ("Django REST", "back"), "uvicorn": ("Uvicorn", "back"),
    "spring-boot-starter-web": ("Spring Boot", "back"), "spring-boot-starter-webmvc": ("Spring Boot", "back"), "spring-boot-starter-webflux": ("Spring WebFlux", "back"),
    "spring-boot-starter-security": ("Spring Security", "back"), "spring-cloud-starter-openfeign": ("OpenFeign", "back"),
    "spring-cloud-starter-gateway": ("Spring Cloud Gateway", "back"), "spring-cloud-starter-netflix-eureka-server": ("Eureka", "back"),
    "spring-cloud-starter-netflix-eureka-client": ("Eureka client", "back"), "spring-cloud-config-server": ("Config Server", "back"),
    "jjwt": ("JWT", "back"), "jjwt-api": ("JWT", "back"), "jsonwebtoken": ("JWT", "back"), "python-jose": ("JWT", "back"), "pyjwt": ("JWT", "back"),
    "langchain": ("LangChain", "back"), "ollama": ("Ollama", "back"), "openai": ("OpenAI", "back"), "python-keycloak": ("Keycloak", "back"),
    # base de données
    "@supabase/supabase-js": ("Supabase", "db"), "supabase_flutter": ("Supabase", "db"), "supabase": ("Supabase", "db"),
    "firebase": ("Firebase", "db"), "firebase_core": ("Firebase", "db"), "cloud_firestore": ("Firestore", "db"),
    "firebase_auth": ("Firebase Auth", "back"), "firebase_database": ("Firebase Realtime DB", "db"),
    "sqflite": ("SQLite (sqflite)", "db"), "hive": ("Hive", "db"), "isar": ("Isar", "db"), "drift": ("Drift", "db"),
    "prisma": ("Prisma", "db"), "@prisma/client": ("Prisma", "db"), "mongoose": ("MongoDB (Mongoose)", "db"),
    "mongodb": ("MongoDB", "db"), "pg": ("PostgreSQL", "db"), "mysql2": ("MySQL", "db"), "mysql": ("MySQL", "db"),
    "sqlite3": ("SQLite", "db"), "better-sqlite3": ("SQLite", "db"), "typeorm": ("TypeORM", "db"), "sequelize": ("Sequelize", "db"),
    "drizzle-orm": ("Drizzle", "db"), "@react-native-async-storage/async-storage": ("AsyncStorage", "db"), "expo-sqlite": ("SQLite (Expo)", "db"),
    "sqlalchemy": ("SQLAlchemy", "db"), "SQLAlchemy": ("SQLAlchemy", "db"), "sqlmodel": ("SQLModel", "db"), "psycopg2": ("PostgreSQL", "db"),
    "psycopg2-binary": ("PostgreSQL", "db"), "psycopg": ("PostgreSQL", "db"), "asyncpg": ("PostgreSQL", "db"), "pymongo": ("MongoDB", "db"), "pymysql": ("MySQL", "db"), "mysql-connector-python": ("MySQL", "db"),
    "faiss-cpu": ("FAISS (index vectoriel)", "db"), "faiss": ("FAISS (index vectoriel)", "db"), "chromadb": ("Chroma (index vectoriel)", "db"),
    "spring-boot-starter-data-jpa": ("JPA / Hibernate", "db"), "mysql-connector-java": ("MySQL", "db"), "mysql-connector-j": ("MySQL", "db"),
    "postgresql": ("PostgreSQL", "db"), "h2": ("H2", "db"), "spring-boot-starter-data-mongodb": ("MongoDB", "db"),
    "room-runtime": ("Room", "db"),
}

HTTP_VERBS = ("get", "post", "put", "delete", "patch")


def _read(f: Path) -> str:
    try:
        if f.stat().st_size > MAX_BYTES:
            return ""
        return f.read_text(errors="replace")
    except OSError:
        return ""


def _secret(name: str) -> bool:
    n = name.lower()
    return n.startswith(".env") or n.endswith((".pem", ".key", ".p12", ".jks", ".keystore")) or "secret" in n or "credential" in n


def _files(root: Path):
    out = []
    stack = [root]
    while stack and len(out) < MAX_FILES:
        d = stack.pop()
        try:
            entries = sorted(d.iterdir())
        except OSError:
            continue
        for e in entries:
            if e.name.startswith(".") and e.name not in (".github",):
                continue
            if e.is_dir():
                if e.name not in SKIP_DIRS and not e.is_symlink():
                    stack.append(e)
            elif not _secret(e.name) and (e.suffix in CODE_EXT or e.name in MANIFESTS or e.name in CONFIGS):
                out.append(e)
    return out


def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def _strip_py(txt: str) -> str:
    """Efface les vraies docstrings et les commentaires (lignes conservées).

    On passe par `ast` : une requête SQL en triple guillemets ou un f\"\"\" fermé en début de
    ligne ne doivent pas être pris pour une docstring. Si le fichier ne se lit pas, on le garde tel quel.
    """
    import ast
    try:
        tree = ast.parse(txt)
    except (SyntaxError, ValueError):
        return txt
    lines = txt.split("\n")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            d = node.body[0]
            if isinstance(d, ast.Expr) and isinstance(getattr(d, "value", None), ast.Constant) and isinstance(d.value.value, str):
                for k in range(d.lineno - 1, d.end_lineno):
                    lines[k] = ""
    import io
    import tokenize
    try:
        for tok in tokenize.generate_tokens(io.StringIO("\n".join(lines)).readline):
            if tok.type == tokenize.COMMENT:
                r, c = tok.start
                lines[r - 1] = lines[r - 1][:c]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return "\n".join(lines)


def _strip_c(txt: str) -> str:
    # seulement les commentaires en début de ligne : "/files/**" dans une route ne doit pas ouvrir un commentaire
    return re.sub(r"^[ \t]*/\*.*?\*/|^[ \t]*//[^\n]*", _blank, txt, flags=re.S | re.M)


def _find_wrappers(A: "Arch", texts: dict):
    """Fonctions locales qui passent leur 1er paramètre à fetch() ou à .rpc() : getJson(url), run(fn, args)."""
    head = re.compile(r"(?:function\s+(\w+)\s*\(\s*(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:useCallback\(\s*)?(?:async\s*)?(?:function\s*)?\(\s*(\w+))")
    for rel, txt in texts.items():
        if not rel.endswith((".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".html")):
            continue
        for m in head.finditer(txt):
            name, p = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if name in ("fetch", "api") or len(name) < 2:
                continue
            body = txt[m.end():m.end() + 1500]
            if re.search(r"\bfetch\(\s*%s\b|\b(?:axios|http|client)(?:\.\w+)?\(\s*%s\b" % (p, p), body):
                A.wrappers["http"].add(name)
            elif re.search(r"\.rpc\(\s*%s\b" % p, body):
                A.wrappers["rpc"].add(name)


def _line(txt: str, pos: int) -> int:
    return txt.count("\n", 0, pos) + 1


def _norm_path(p: str) -> str:
    """/api/users/{id} , /api/users/:id , /api/users/<int:id> , ${API}/api/users/${id} -> /api/users/*"""
    p = re.sub(r"^https?://[^/]+", "", p.strip())
    p = re.sub(r"^(\$\{[^}]+\}|\$\w+|\{\w+\})+", "", p)
    p = re.sub(r"\$\{[^}]*\}|\$\w+", "*", p)
    p = re.split(r"[?#]", p)[0]
    p = re.sub(r"\{[^}]*\}|:[A-Za-z_]\w*|<[^>]*>", "*", p)
    p = re.sub(r"/+", "/", "/" + p.strip("/"))
    return p.lower()


class Arch:
    def __init__(self, name: str, root: Path):
        self.name, self.root = name, root
        self.nodes: dict[str, dict] = {}
        self.edges: dict[tuple, dict] = {}
        self.routes: list[dict] = []
        self.tables: dict[str, dict] = {}
        self.calls: list[dict] = []          # appels HTTP sortants (front ou client)
        self.stack: dict[str, set] = defaultdict(set)
        self.engines: dict[str, str] = {}   # moteur -> preuve
        self.notes: list[str] = []
        self.invokes: list[tuple] = []
        self.wrappers: dict[str, set] = {"http": set(), "rpc": set()}      # supabase.functions.invoke('nom')
        self.includes: list[tuple] = []     # Django : path("api/", include("api.urls"))

    # --- construction
    def node(self, nid, label, layer, typ, file, line=1, detail="", group=""):
        if nid not in self.nodes:
            self.nodes[nid] = {"id": nid, "label": label, "layer": layer, "type": typ, "file": file,
                               "line": line, "detail": detail, "group": group}
        return nid

    def edge(self, a, b, kind, origin="code", label=""):
        if a == b or a not in self.nodes or b not in self.nodes:
            return
        k = (a, b, kind)
        if k not in self.edges:
            self.edges[k] = {"from": a, "to": b, "kind": kind, "origin": origin, "label": label}

    def table(self, name, source, file, line, columns=None, fks=None, kind="table"):
        key = name.lower()
        t = self.tables.get(key)
        if not t:
            t = self.tables[key] = {"name": name, "source": source, "file": file, "line": line,
                                    "columns": [], "fks": [], "kind": kind}
            self.node("T:" + key, name, "db", kind, file, line)
        for c in columns or []:
            if c not in t["columns"]:
                t["columns"].append(c)
        for fk in fks or []:
            if fk not in t["fks"]:
                t["fks"].append(fk)
        return "T:" + key


def _module_of(rel: Path, modules: list[str]) -> str:
    s = rel.as_posix()
    best = ""
    for m in modules:
        if m and (s.startswith(m + "/")) and len(m) > len(best):
            best = m
    return best


# ---------------------------------------------------------------- manifestes et config
def _scan_manifest(A: Arch, f: Path, txt: str):
    deps = set()
    n = f.name
    if n == "package.json":
        try:
            j = json.loads(txt)
            deps = set(j.get("dependencies", {})) | set(j.get("devDependencies", {}))
        except ValueError:
            pass
    elif n == "pubspec.yaml":
        deps = set(re.findall(r"^\s{2}([a-z_0-9]+):", txt, re.M))
        if "sdk: flutter" in txt:
            deps.add("flutter")
    elif n == "pom.xml":
        deps = set(re.findall(r"<artifactId>([^<]+)</artifactId>", txt))
    elif n.startswith("build.gradle"):
        deps = set(re.findall(r"[\"'][\w.\-]+:([\w.\-]+)(?::[^\"']*)?[\"']", txt))
        if "com.android" in txt:
            A.stack["front"].add("Android")
    elif n == "requirements.txt":
        deps = {re.split(r"[<>=\[; ~!]", l.strip())[0] for l in txt.splitlines() if l.strip() and not l.lstrip().startswith("#")}
    elif n == "pyproject.toml":
        deps = set(re.findall(r"^\s*[\"']?([A-Za-z0-9_.\-]+)\s*[<>=~\"'\[]", txt, re.M))
    if any(d.startswith("spring-boot-starter") for d in deps):
        A.stack["back"].add("Spring Boot")
    for d in deps:
        hit = DEPS.get(d) or DEPS.get(d.lower())
        if hit:
            A.stack[hit[1]].add(hit[0])
            if hit[1] == "db":
                A.engines.setdefault(hit[0], f"dépendance {d}")


def _scan_config(A: Arch, f: Path, txt: str):
    # on ne garde que le TYPE de base, jamais l'URL, l'utilisateur ou le mot de passe
    low = txt.lower()
    for key, eng in (("jdbc:mysql", "MySQL"), ("jdbc:postgresql", "PostgreSQL"), ("jdbc:h2", "H2"), ("jdbc:mariadb", "MariaDB"),
                     ("jdbc:oracle", "Oracle"), ("jdbc:sqlserver", "SQL Server"), ("mongodb://", "MongoDB"), ("mongodb+srv", "MongoDB"),
                     ("image: postgres", "PostgreSQL"), ("image: mysql", "MySQL"), ("image: mongo", "MongoDB"), ("image: redis", "Redis"),
                     ("django.db.backends.sqlite3", "SQLite"), ("django.db.backends.postgresql", "PostgreSQL"), ("django.db.backends.mysql", "MySQL")):
        if key in low:
            A.engines.setdefault(eng, f"configuration {f.name}")
            A.stack["db"].add(eng)


# ---------------------------------------------------------------- SQL et Prisma
SQL_CREATE = re.compile(r"create\s+table\s+(?:if\s+not\s+exists\s+)?([\w.\"`\[\]]+)\s*\((.*?)\)\s*;", re.I | re.S)
SQL_REF = re.compile(r"references\s+([\w.\"`]+)", re.I)
SQL_ALTER_FK = re.compile(r"alter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?([\w.\"`]+)[^;]*?references\s+([\w.\"`]+)", re.I)
SQL_FUNC = re.compile(r"create\s+(?:or\s+replace\s+)?function\s+([\w.\"]+)\s*\((.*?)(?:\$\$|\$\w+\$)(.*?)(?:\$\$|\$\w+\$)", re.I | re.S)


def _clean_ident(s: str) -> str:
    s = s.strip().strip('"`[]')
    return s.split(".")[-1].strip('"`[]')


def _scan_sql(A: Arch, rel: str, txt: str, source="sql"):
    for m in SQL_CREATE.finditer(txt):
        name = _clean_ident(m.group(1))
        body = m.group(2)
        cols, fks = [], []
        depth, cur, parts = 0, "", []
        for ch in body:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        for p in parts:
            p = p.strip()
            if not p:
                continue
            first = p.split()[0].lower().strip('"`')
            r = SQL_REF.search(p)
            if r:
                fks.append(_clean_ident(r.group(1)))
            if first in ("primary", "foreign", "constraint", "unique", "check", "key", "index"):
                continue
            cols.append(_clean_ident(p.split()[0]))
        A.table(name, source, rel, _line(txt, m.start()), cols, fks)
    for m in SQL_ALTER_FK.finditer(txt):
        a, b = _clean_ident(m.group(1)), _clean_ident(m.group(2))
        if a.lower() in A.tables:
            A.table(a, source, rel, _line(txt, m.start()), fks=[b])


def _scan_sql_funcs(A: Arch, rel: str, txt: str):
    """Fonctions SQL (Supabase rpc) : elles deviennent des éléments reliés aux tables qu'elles touchent."""
    for m in SQL_FUNC.finditer(txt):
        name = _clean_ident(m.group(1))
        body = m.group(3)
        fid = A.node("F:" + name.lower(), name, "db", "fonction SQL", rel, _line(txt, m.start()))
        for tm in re.finditer(r"\b(from|into|update|join)\s+([\w.\"]+)", body, re.I):
            t = _clean_ident(tm.group(2)).lower()
            if t in A.tables:
                w = tm.group(1).lower() in ("into", "update") or bool(re.search(r"delete\s+$", body[max(0, tm.start() - 12):tm.start()], re.I))
                A.edge(fid, "T:" + t, "writes" if w else "reads", "code", f"{rel}:{_line(txt, m.start())}")


def _scan_prisma(A: Arch, rel: str, txt: str):
    names = set(re.findall(r"^model\s+(\w+)\s*\{", txt, re.M))
    for m in re.finditer(r"^model\s+(\w+)\s*\{(.*?)^\}", txt, re.M | re.S):
        cols, fks = [], []
        for ln in m.group(2).splitlines():
            ln = ln.strip()
            if not ln or ln.startswith(("//", "@@")):
                continue
            parts = ln.split()
            if len(parts) >= 2:
                typ = parts[1].rstrip("?[]")
                if typ in names:
                    if "@relation" in ln:
                        fks.append(typ)
                else:
                    cols.append(parts[0])
        A.table(m.group(1), "prisma", rel, _line(txt, m.start()), cols, fks)
    pv = re.search(r'provider\s*=\s*"(postgresql|mysql|sqlite|mongodb|sqlserver)"', txt)
    if pv:
        eng = {"postgresql": "PostgreSQL", "mysql": "MySQL", "sqlite": "SQLite", "mongodb": "MongoDB", "sqlserver": "SQL Server"}[pv.group(1)]
        A.engines.setdefault(eng, "schema.prisma")
        A.stack["db"].add(eng)


# ---------------------------------------------------------------- requêtes vers la base dans le code
DB_CALLS = [
    # (regex, moteur, sorte) ; le groupe 1 est le nom de la table / collection
    (re.compile(r"""\.from\(\s*['"`]([\w\-]+)['"`]\s*\)((?:\s*\.\s*\w+)?)"""), "Supabase", "table"),
    (re.compile(r"""\.collection\(\s*['"`]([\w\-]+)['"`]\s*\)((?:\s*\.\s*\w+)?)"""), "Firestore", "collection"),
    (re.compile(r"""collection\(\s*\w+\s*,\s*['"`]([\w\-]+)['"`]"""), "Firestore", "collection"),
    (re.compile(r"""\.ref\(\s*['"`]([\w\-]+)['"`]"""), "Firebase Realtime DB", "collection"),
    (re.compile(r"""prisma\.(\w+)\.(\w+)"""), "Prisma", "table"),
    (re.compile(r"""mongoose\.model\(\s*['"`](\w+)['"`]"""), "MongoDB (Mongoose)", "collection"),
    (re.compile(r"""\bdb\[\s*['"](\w+)['"]\s*\]"""), "MongoDB", "collection"),
    (re.compile(r"""\b(?:FROM|INTO|UPDATE|JOIN)\s+["`]?([A-Za-z_]\w*)["`]?""", re.I), "SQL", "table"),
]
WRITE_WORDS = ("insert", "update", "upsert", "delete", "add", "set", "create", "remove", "save", "push", "destroy")


def _db_refs(A: Arch, nid: str, rel: str, txt: str):
    rpc = [r"""\.rpc\(\s*['"`](\w+)['"`]"""]
    if A.wrappers.get("rpc"):
        rpc.append(r"""\b(?:%s)\(\s*['"`](\w+)['"`]""" % "|".join(map(re.escape, sorted(A.wrappers["rpc"]))))
    if rel.endswith(".py") and not re.search(r"^\s*(from|import)\s+supabase", txt, re.M):
        rpc = []
    for m in (m for r in rpc for m in re.finditer(r, txt)):
        fid = "F:" + m.group(1).lower()
        if fid not in A.nodes:
            A.node(fid, m.group(1), "db", "fonction SQL", rel, _line(txt, m.start()))
        A.edge(nid, fid, "rpc", "code", f"{rel}:{_line(txt, m.start())}")
        A.engines.setdefault("Supabase", f"{rel}:{_line(txt, m.start())}")
    for m in re.finditer(r"""functions\.invoke\(\s*['"`]([\w\-]+)['"`]""", txt):
        A.invokes.append((nid, m.group(1), rel, _line(txt, m.start())))
    for rx, eng, kind in DB_CALLS:
        for m in rx.finditer(txt):
            name = m.group(1)
            if eng == "SQL":
                # seulement dans une chaîne qui ressemble à une requête SQL
                start = max(0, m.start() - 80)
                ctx = txt[start:m.end() + 40]
                if not re.search(r"""['"`]\s*(select|insert|update|delete|create)\b""", ctx, re.I) or name.lower() in ("the", "a", "set", "where", "select", "values", "table", "if"):
                    continue
                if name.lower() not in A.tables and not re.search(r"(sqlite|sqflite|rawquery|execute|cursor|query|db\.|jdbc|sql)", txt, re.I):
                    continue
                op = re.search(r"\b(insert|update|delete)\b", ctx, re.I)
                write = bool(op)
            elif eng == "Prisma":
                if name.startswith("$"):
                    continue
                write = any(w in m.group(2).lower() for w in WRITE_WORDS)
            else:
                chain = txt[m.end(1):m.end(1) + 300].split(";")[0]
                write = bool(re.search(r"\.(%s)\w*\s*\(" % "|".join(WRITE_WORDS), chain))
                if eng == "Supabase" and re.search(r"storage\s*$", txt[max(0, m.start() - 40):m.start()]):
                    kind = "stockage"
                    write = bool(re.search(r"\.(upload|update|remove|move)\s*\(", chain))
            if eng != "SQL":
                A.engines.setdefault(eng if eng != "SQL" else "SQL", f"{rel}:{_line(txt, m.start())}")
                A.stack["db"].add(eng)
            tid = A.table(name, eng.lower(), rel, _line(txt, m.start()), kind=kind)
            kind = {"Supabase": "table"}.get(eng, kind)
            A.edge(nid, tid, "writes" if write else "reads", "code", f"{rel}:{_line(txt, m.start())}")


# ---------------------------------------------------------------- appels HTTP sortants
HTTP_CALLS = [
    re.compile(r"""\b(?:fetch|api|apiFetch|apiRequest|apiCall|request|fetchJson|fetchApi|callApi|authFetch|http)\(\s*(?:`([^`]+)`|['"]([^'"]+)['"])((?:\s*\+\s*[\w.\[\]()]+(?:\s*\+\s*[`'"][^`'"]*[`'"])?)*)(?:\s*,\s*\{[^}]*?method\s*:\s*['"](\w+)['"])?""", re.S),
    re.compile(r"""\b(?:axios|api|http|client|instance|\$http)\.(get|post|put|delete|patch)\(\s*[`'"]([^`'"]+)[`'"]"""),
    re.compile(r"""\brequests\.(get|post|put|delete|patch)\(\s*f?['"]([^'"]+)['"]"""),
    re.compile(r"""\bhttp\.(get|post|put|delete|patch)\(\s*Uri\.parse\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""Uri\.(?:https?|parse)\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""['"](https?://(?:localhost|127\.0\.0\.1|10\.0\.2\.2|[\w\-]+-service|api\.[\w.\-]+)(?::\d+)?/[\w\-/{}:$.]*)['"]"""),
]


def _wrap_rx(names):
    """Appels d'une fonction locale qui enveloppe fetch() : getJson('/api/x', …)"""
    return re.compile(r"""\b(?:%s)\(\s*(?:`([^`]+)`|['"]([^'"]+)['"])((?:\s*\+\s*[\w.\[\]()]+(?:\s*\+\s*[`'"][^`'"]*[`'"])?)*)(?:\s*,\s*\{[^}]*?method\s*:\s*['"](\w+)['"])?""" % "|".join(map(re.escape, names)), re.S)


def _http_calls(A: Arch, nid: str, rel: str, txt: str):
    rxs = list(HTTP_CALLS)
    if A.wrappers.get("http"):
        rxs.append(_wrap_rx(sorted(A.wrappers["http"])))
    for i, rx in enumerate(rxs):
        for m in rx.finditer(txt):
            if i == 0 or i >= len(HTTP_CALLS):
                url, verb = m.group(1) or m.group(2), (m.group(4) or "GET")
                if m.group(3):  # '/x/' + id + '/y'
                    url += re.sub(r"""\s*\+\s*[`'"]([^`'"]*)[`'"]""", r"\1", re.sub(r"\s*\+\s*[\w.\[\]()]+", "{x}", m.group(3)))
                    url = re.sub(r"(?<!/)\{x\}(?=$|[?&#])", "", url)  # '/analytics' + q : une query string
            elif i >= 4:
                url, verb = m.group(1), "GET"
            else:
                verb, url = m.group(1), m.group(2)
            if not url or url.startswith(("data:", "#", "mailto:")) or url.endswith((".png", ".jpg", ".svg", ".css", ".js", ".json", ".html", ".woff2")):
                continue
            path = _norm_path(url)
            if path in ("/", "/*"):
                continue
            if any(c["from"] == nid and c["path"] == path and c["line"] == _line(txt, m.start()) for c in A.calls[-6:]):
                continue
            A.calls.append({"from": nid, "method": verb.upper(), "path": path, "raw": re.sub(r"^https?://[^/]+", "", url)[:120],
                            "file": rel, "line": _line(txt, m.start())})


# ---------------------------------------------------------------- Java / Kotlin (Spring)
J_CLASS = re.compile(r"(?:public\s+|abstract\s+|final\s+|open\s+|data\s+)*(class|interface|enum|record)\s+(\w+)")
J_MAP = re.compile(r"@(Get|Post|Put|Delete|Patch|Request)Mapping\s*(?:\(\s*(?:value\s*=\s*|path\s*=\s*)?\{?\s*\"([^\"]*)\"[^)]*\))?")


def _scan_java(A: Arch, rel: str, txt: str, group: str, known: dict):
    m = J_CLASS.search(txt)
    if not m:
        return
    cls = m.group(2)
    head = txt[:m.start()]
    ann = set(re.findall(r"@(\w+)", head))
    line = _line(txt, m.start())
    nid = "C:" + (group + "/" if group else "") + cls
    low = rel.lower()
    if {"RestController", "Controller"} & ann:
        layer, typ = "api", "contrôleur"
    elif "FeignClient" in ann:
        layer, typ = "service", "client HTTP (Feign)"
    elif "Repository" in ann or re.search(r"extends\s+\w*Repository\s*<", txt):
        layer, typ = "data", "repository"
    elif "Entity" in ann or "Document" in ann:
        layer, typ = "data", "entité"
    elif "Embeddable" in ann:
        layer, typ = "data", "objet intégré"
    elif "Service" in ann or "Component" in ann and "/service" in low:
        layer, typ = "service", "service"
    elif {"SpringBootApplication", "EnableEurekaServer", "EnableConfigServer"} & ann:
        layer, typ = "service", "application"
    elif {"Configuration", "EnableWebSecurity"} & ann or "/config" in low or "/security" in low:
        layer, typ = "service", "configuration"
    elif "/dto" in low or "/model" in low or "/entities" in low or "/entity" in low:
        layer, typ = "data", "modèle"
    elif "/service" in low:
        layer, typ = "service", "service"
    elif "Filter" in cls or "/filter" in low:
        layer, typ = "service", "filtre"
    else:
        layer, typ = "service", "classe"
    detail = ""
    if "EnableEurekaServer" in ann:
        detail = "Annuaire de services Eureka"
    elif "EnableConfigServer" in ann:
        detail = "Serveur de configuration"
    A.node(nid, cls, layer, typ, rel, line, detail, group)
    known.setdefault(cls, []).append(nid)

    # routes
    if layer == "api" or typ.startswith("client"):
        prefix = ""
        pm = re.search(r"@RequestMapping\s*\(\s*(?:value\s*=\s*|path\s*=\s*)?\{?\s*\"([^\"]*)\"", head)
        if pm:
            prefix = pm.group(1)
        body_start = m.end()
        for mm in J_MAP.finditer(txt, body_start):
            verb = mm.group(1).upper()
            if verb == "REQUEST":
                vm = re.search(r"RequestMethod\.(\w+)", txt[mm.start():mm.start() + 200])
                verb = vm.group(1) if vm else "ANY"
            sub = mm.group(2) or ""
            after = txt[mm.end():mm.end() + 400]
            hm = re.search(r"(?:public\s+)?[\w<>\[\],.? ]+\s+(\w+)\s*\(", after)
            handler = hm.group(1) if hm else ""
            path = "/" + "/".join(x.strip("/") for x in (prefix, sub) if x.strip("/"))
            if layer == "api":
                A.routes.append({"method": verb, "path": path, "norm": _norm_path(path), "handler": f"{cls}.{handler}", "node": nid,
                                 "file": rel, "line": _line(txt, mm.start()), "group": group})
            else:
                A.calls.append({"from": nid, "method": verb, "path": _norm_path(path), "raw": path, "file": rel,
                                "line": _line(txt, mm.start()), "target": (re.search(r"@FeignClient\s*\(\s*(?:name\s*=\s*|value\s*=\s*)?\"([^\"]+)\"", head) or [None, ""])[1]})

    # entité -> table
    if typ == "entité":
        tm = re.search(r"@(?:Table|Document)\s*\(\s*(?:name\s*=\s*|collection\s*=\s*)?\"(\w+)\"", head)
        tname = tm.group(1) if tm else re.sub(r"(?<!^)(?=[A-Z])", "_", cls).lower()
        cols = []
        fks = []
        for fm in re.finditer(r"((?:@\w+(?:\([^)]*\))?\s*)*)(?:private|protected|public)\s+([\w<>, ?]+?)\s+(\w+)\s*(?:=[^;]*)?;", txt[m.end():]):
            anns, typ_, fname = fm.group(1), fm.group(2), fm.group(3)
            if "Transient" in anns or "static" in typ_:
                continue
            if "Embedded" in anns:
                cols.append(fname + " (intégré)")
                continue
            rel_ = re.search(r"@(ManyToOne|OneToOne|OneToMany|ManyToMany)(\([^)]*\))?", anns)
            if rel_:
                tgt = re.sub(r".*<\s*(\w+)\s*>.*", r"\1", typ_).strip()
                if rel_.group(1) == "OneToMany" or "mappedBy" in (rel_.group(2) or ""):
                    continue  # la clé étrangère est de l'autre côté
                fks.append(tgt)
            else:
                cols.append(fname)
        tid = A.table(tname, "jpa", rel, line, cols, [])
        A.tables[tname.lower()]["entity"] = cls
        A.tables[tname.lower()]["_fk_classes"] = fks
        A.edge(nid, tid, "maps", "code" if tm else "déduit")
    # repository -> entité
    rm = re.search(r"extends\s+\w*Repository\s*<\s*(\w+)", txt)
    if rm:
        A.nodes[nid]["_entity"] = rm.group(1)
    A.nodes[nid]["_refs"] = set(re.findall(r"\b([A-Z]\w+)\b", txt[m.end():]))
    A.nodes[nid]["_jimp"] = {x.replace(".", "/") for x in re.findall(r"^import\s+(?:static\s+)?([\w.]+)\s*;", txt, re.M)}
    if layer != "data":
        _db_refs(A, nid, rel, txt)
        _http_calls(A, nid, rel, txt)
    if "/static/" in low or "/templates/" in low:
        pass


# ---------------------------------------------------------------- Python
PY_ROUTE = re.compile(r"@(\w+)\.(get|post|put|delete|patch|route|api_route|websocket)\(\s*['\"]([^'\"]*)['\"]([^)]*)\)\s*\n\s*(?:async\s+)?def\s+(\w+)")
DJ_PATH = re.compile(r"\b(?:re_)?path\(\s*r?['\"]([^'\"]*)['\"]\s*,\s*([\w.]+)")


def _scan_python(A: Arch, rel: str, txt: str, group: str):
    low = rel.lower()
    stem = Path(rel).stem
    if "/migrations/" in "/" + low or "/alembic/" in "/" + low or stem.startswith("test_") or "/tests/" in "/" + low:
        return None
    hs = []  # serveur http.server : routes lues dans do_GET / do_POST
    if re.search(r"BaseHTTPRequestHandler|SimpleHTTPRequestHandler", txt) and re.search(r"def\s+do_(GET|POST|PUT|DELETE|PATCH)", txt):
        defs = [(m.start(), m.group(1)) for m in re.finditer(r"def\s+do_(GET|POST|PUT|DELETE|PATCH)\b", txt)]
        for m in re.finditer(r"""(?:self\.path|path|parsed\.path|url\.path|route)\s*(==|\.startswith\(|in\s*\(?)\s*['"]([^'"]+)['"]""", txt):
            if not m.group(2).startswith("/"):
                continue
            verb = next((v for pos, v in reversed(defs) if pos < m.start()), None)
            if verb:
                hs.append((verb, m.group(2), "startswith" in m.group(1), m.start()))
    routes = list(PY_ROUTE.finditer(txt))
    is_ui = bool(re.search(r"^\s*import\s+(streamlit|gradio)|^\s*from\s+(streamlit|gradio)", txt, re.M)) or "tkinter" in txt[:3000] or "PyQt" in txt[:3000]
    models_sa = list(re.finditer(r"^class\s+(\w+)\(([^)]*(?:\bBase\b|\bdb\.Model\b|table\s*=\s*True)[^)]*)\):", txt, re.M))
    models_dj = list(re.finditer(r"^class\s+(\w+)\(([^)]*models\.Model[^)]*)\):", txt, re.M))
    pyd = re.findall(r"^class\s+(\w+)\(\s*BaseModel\s*\):", txt, re.M)
    if routes or hs or stem in ("views", "urls", "api", "routes", "endpoints") or "/routers/" in low or "/api/" in low:
        layer, typ = "api", "routes"
    elif is_ui:
        layer, typ = "ui", "écran"
    elif models_sa or models_dj:
        layer, typ = "data", "modèles"
    elif pyd and len(pyd) * 30 > txt.count("\n"):
        layer, typ = "data", "schémas"
    elif stem.startswith("test") or "/tests/" in low:
        return None
    else:
        layer, typ = "service", "module"
    label = rel if stem in ("main", "app", "__init__", "views", "models", "urls") else stem
    nid = A.node("P:" + rel, label, layer, typ, rel, 1, "", group)
    for m in routes:
        verb = m.group(2).upper()
        if verb in ("ROUTE", "API_ROUTE"):
            mv = re.search(r"methods\s*=\s*\[([^\]]+)\]", m.group(4))
            verb = ",".join(x.strip(" '\"").upper() for x in mv.group(1).split(",")) if mv else "GET"
        prefix = ""
        pr = re.search(r"APIRouter\(\s*prefix\s*=\s*['\"]([^'\"]+)['\"]", txt)
        if pr and m.group(1) != "app":
            prefix = pr.group(1)
        path = prefix + m.group(3)
        A.routes.append({"method": verb, "path": path or "/", "norm": _norm_path(path), "handler": m.group(5), "node": nid,
                         "file": rel, "line": _line(txt, m.start()), "group": group})
    for verb, path, pre, pos in hs:
        A.routes.append({"method": verb, "path": path + ("…" if pre else ""), "norm": _norm_path(path), "prefix": pre, "handler": "do_" + verb,
                         "node": nid, "file": rel, "line": _line(txt, pos), "group": group})
    if stem == "urls":
        for m in re.finditer(r"""\b(?:re_)?path\(\s*r?['"]([^'"]*)['"]\s*,\s*include\(\s*['"]([\w.]+)['"]""", txt):
            A.includes.append((m.group(1), m.group(2)))
        for m in DJ_PATH.finditer(txt):
            if m.group(2) == "include":
                continue
            A.routes.append({"method": "ANY", "path": "/" + m.group(1), "norm": _norm_path("/" + m.group(1)), "handler": m.group(2), "node": nid,
                             "file": rel, "line": _line(txt, m.start()), "group": group})
    for m in models_sa:
        body = txt[m.end():m.end() + 4000]
        nxt = re.search(r"^\S", body, re.M)
        body = body[:nxt.start()] if nxt else body
        tn = re.search(r"__tablename__\s*=\s*['\"](\w+)['\"]", body)
        cols = re.findall(r"^\s+(\w+)\s*(?::\s*[^=\n]+)?=\s*(?:Column|mapped_column|Field|db\.Column)\(", body, re.M)
        fks = [x.split(".")[0] for x in re.findall(r"ForeignKey\(\s*['\"]([\w.]+)['\"]", body)]
        tid = A.table(tn.group(1) if tn else m.group(1).lower(), "sqlalchemy", rel, _line(txt, m.start()), cols, fks)
        A.tables[tid[2:]]["entity"] = m.group(1)
        A.edge(nid, tid, "maps", "code" if tn else "déduit")
        A.stack["db"].add("SQLAlchemy")
    for m in models_dj:
        body = txt[m.end():m.end() + 4000]
        nxt = re.search(r"^\S", body, re.M)
        body = body[:nxt.start()] if nxt else body
        cols = re.findall(r"^\s+(\w+)\s*=\s*models\.\w+Field\(", body, re.M)
        fks = re.findall(r"models\.(?:ForeignKey|OneToOneField|ManyToManyField)\(\s*['\"]?(\w+)", body)
        app = Path(rel).parent.name
        tid = A.table(f"{app}_{m.group(1).lower()}", "django", rel, _line(txt, m.start()), cols, [f"{app}_{f.lower()}" for f in fks if f != "self"])
        A.tables[f"{app}_{m.group(1).lower()}"]["entity"] = m.group(1)
        A.edge(nid, tid, "maps", "déduit")
        A.stack["back"].add("Django")
    if re.search(r"faiss\.(write_index|read_index|Index)|FAISS\.(from_|load_local)", txt):
        tid = A.table("index FAISS", "faiss", rel, 1, kind="index vectoriel")
        A.edge(nid, tid, "writes" if re.search(r"write_index|save_local|add\(", txt) else "reads", "code")
        A.engines.setdefault("FAISS (index vectoriel)", rel)
    if re.search(r"chromadb\.|Chroma\(", txt):
        tid = A.table("index Chroma", "chroma", rel, 1, kind="index vectoriel")
        A.edge(nid, tid, "reads", "code")
        A.engines.setdefault("Chroma (index vectoriel)", rel)
    if re.search(r"sqlite3\.connect", txt):
        A.engines.setdefault("SQLite", rel)
        A.stack["db"].add("SQLite")
    orm = [(m.group(1), m.group(2)) for m in re.finditer(r"\b([A-Z]\w+)\.objects\.(\w+)", txt)]
    orm += [(m.group(1), "query") for m in re.finditer(r"\b(?:query|select)\(\s*([A-Z]\w+)", txt)]
    orm += [(m.group(1), "add") for m in re.finditer(r"session\.add\(\s*([A-Z]\w+)\(", txt)]
    if orm:
        A.nodes[nid]["_orm"] = orm
    _db_refs(A, nid, rel, txt)
    _http_calls(A, nid, rel, txt)
    A.nodes[nid]["_imports"] = re.findall(r"^\s*(?:from\s+([\w.]+)\s+import\s+([\w, ()]+)|import\s+([\w.]+))", txt, re.M)
    return nid


# ---------------------------------------------------------------- JS / TS / Vue / Svelte
JS_IMPORT = re.compile(r"""(?:import\s+(?:[\w*{}\s,]+\s+from\s+)?|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")
EXPRESS = re.compile(r"""\b(app|router|server|\w+Router)\.(get|post|put|delete|patch|all)\(\s*['"`]([^'"`]+)['"`]""")


def _scan_js(A: Arch, rel: str, txt: str, group: str):
    low = "/" + rel.lower()
    stem = Path(rel).stem
    name = Path(rel).name
    is_test = re.search(r"\.(test|spec)\.|/__tests__/|/tests?/", low)
    if is_test or name.endswith(".d.ts") or name in ("babel.config.js", "metro.config.js", "tailwind.config.js", "postcss.config.js", "vite.config.ts", "vite.config.js", "next.config.js", "eslint.config.js", "app.config.js", "jest.config.js"):
        return None
    jsx = rel.endswith((".jsx", ".tsx", ".vue", ".svelte")) or bool(re.search(r"return\s*\(\s*<|React\.createElement|<View\b|<div\b", txt))
    express = list(EXPRESS.finditer(txt))
    suf = re.search(r"\.(controller|router|routes|route|service|model|entity|schema|dto|repository|repo|mapper|utils?|helper|middleware|guard|module)\.(t|j)sx?$", name)
    front = bool(A.stack["front"] - {"Axios", "Tailwind"})
    if express and not jsx:
        layer, typ = "api", "routes"
    elif suf and not jsx:
        k = suf.group(1)
        layer, typ = {"controller": ("api", "contrôleur"), "router": ("api", "routes"), "routes": ("api", "routes"), "route": ("api", "routes"),
                      "service": ("service", "service"), "repository": ("data", "repository"), "repo": ("data", "repository"),
                      "model": ("data", "modèle"), "entity": ("data", "entité"), "schema": ("data", "schéma"), "dto": ("data", "modèle"),
                      "middleware": ("service", "middleware"), "guard": ("service", "middleware"), "module": ("service", "module")}.get(k, ("service", "module"))
    elif re.search(r"/pages/api/|/app/api/|/api/.*route\.(t|j)s$", low):
        layer, typ = "api", "route API"
    elif (jsx or front) and re.search(r"/(pages|screens|views|routes)/", low) or re.search(r"/app/.*(page|layout|_layout|index)\.(t|j)sx?$", low) or (re.search(r"^/(src/)?app/", low) and "Expo Router" in A.stack["front"]) or re.search(r"(screen|page)$", stem.lower()):
        layer, typ = "ui", "écran"
    elif re.search(r"/(hooks?|stores?|context|contexts|state|redux|slices|providers?)/", low) or re.match(r"use[A-Z]", stem):
        layer, typ = "ui", "état"
    elif jsx or re.search(r"/components?/|/ui/|/widgets?/", low):
        layer, typ = "ui", "composant"
    elif re.search(r"/(lib|services?|api|utils?|helpers?|clients?|server|backend|models?|db|database|repositories?)/", low) or re.search(r"(service|api|client|supabase|firebase|db|repository)$", stem.lower()):
        layer, typ = ("data", "accès aux données") if re.search(r"/(models?|db|database|repositories?)/|repository$|supabase|firebase", low) else ("service", "service")
    elif rel.endswith(".html"):
        layer, typ = "ui", "page"
    elif re.search(r"/(assets|static|public|js|web|www|frontend)/", low):
        layer, typ = "ui", "script"
    else:
        layer, typ = "service", "module"
    label = stem if stem not in ("index", "page", "route", "layout", "_layout") else "/".join(Path(rel).parts[-2:])
    nid = A.node("J:" + rel, label, layer, typ, rel, 1, "", group)
    for m in express:
        A.routes.append({"method": m.group(2).upper(), "path": m.group(3), "norm": _norm_path(m.group(3)), "handler": m.group(1),
                         "node": nid, "file": rel, "line": _line(txt, m.start()), "group": group})
    if typ == "route API":
        p = re.sub(r"^.*?/(pages|app)/", "/", "/" + rel)
        p = re.sub(r"/route\.(t|j)s$|\.(t|j)sx?$", "", p)
        p = re.sub(r"\[([^\]]+)\]", r":\1", p)
        verbs = re.findall(r"export\s+(?:async\s+)?function\s+(GET|POST|PUT|DELETE|PATCH)", txt) or ["ANY"]
        for v in verbs:
            A.routes.append({"method": v, "path": p, "norm": _norm_path(p), "handler": stem, "node": nid, "file": rel, "line": 1, "group": group})
    _db_refs(A, nid, rel, txt)
    _http_calls(A, nid, rel, txt)
    A.nodes[nid]["_imports"] = JS_IMPORT.findall(txt)
    return nid


# ---------------------------------------------------------------- Dart / Flutter
def _scan_dart(A: Arch, rel: str, txt: str, group: str, known: dict):
    low = "/" + rel.lower()
    if "/test/" in low or rel.endswith((".g.dart", ".freezed.dart")):
        return None
    classes = re.findall(r"^(?:abstract\s+)?class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+with\s+([\w, ]+))?", txt, re.M)
    stem = Path(rel).stem
    kinds = {c[1] for c in classes}
    mixins = " ".join(c[2] for c in classes)
    if re.search(r"/(pages?|screens?|views?)/", low) or re.search(r"_(page|screen|view)$", stem):
        layer, typ = "ui", "écran"
    elif kinds & {"ChangeNotifier", "Cubit", "Bloc", "StateNotifier", "GetxController", "Notifier", "AsyncNotifier"} or "ChangeNotifier" in mixins or re.search(r"/(providers?|blocs?|cubits?|state|controllers?|viewmodels?)/", low):
        layer, typ = "ui", "état"
    elif kinds & {"StatelessWidget", "StatefulWidget", "ConsumerWidget", "HookWidget", "ConsumerStatefulWidget"} or re.search(r"/(components?|widgets?)/", low):
        layer, typ = "ui", "composant"
    elif re.search(r"/(models?|entities|data)/", low):
        layer, typ = "data", "modèle"
    elif re.search(r"/(repositories?|database|db|dao)/", low) or re.search(r"(repository|database|dao|db)$", stem):
        layer, typ = "data", "accès aux données"
    else:
        layer, typ = "service", "service" if re.search(r"service|api|manager|auth|client", stem) else "module"
    label = classes[0][0] if classes and len(classes) <= 3 else stem
    nid = A.node("D:" + rel, label, layer, typ, rel, 1, "", group)
    for c in classes:
        if not c[0].startswith("_"):
            known.setdefault(c[0], []).append(nid)
    A.nodes[nid]["_refs"] = set(re.findall(r"\b([A-Z]\w+)\s*\(", txt))
    A.nodes[nid]["_imports"] = re.findall(r"""^import\s+['"]([^'"]+)['"]""", txt, re.M)
    if "FirebaseAuth" in txt or "supabase.auth" in txt:
        A.nodes[nid]["detail"] = (A.nodes[nid]["detail"] + " authentification").strip()
    _db_refs(A, nid, rel, txt)
    _http_calls(A, nid, rel, txt)
    return nid


# ---------------------------------------------------------------- liaisons
def _resolve_js(src: str, spec: str, files: set, alias_roots: list[str]) -> str | None:
    if spec.startswith("."):
        base = (Path(src).parent / spec).as_posix()
    elif spec.startswith(("@/", "~/")):
        base = None
        for r in alias_roots:
            cand = (Path(r) / spec[2:]).as_posix() if r else spec[2:]
            for ext in ("", ".ts", ".tsx", ".js", ".jsx", ".vue", "/index.ts", "/index.tsx", "/index.js"):
                if _clean(cand + ext) in files:
                    return _clean(cand + ext)
        return None
    else:
        return None
    for ext in ("", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".vue", ".svelte", "/index.ts", "/index.tsx", "/index.js", "/index.jsx"):
        c = _clean(base + ext)
        if c in files:
            return c
    return None


def _clean(p: str) -> str:
    parts = []
    for x in p.split("/"):
        if x == "..":
            if parts:
                parts.pop()
        elif x and x != ".":
            parts.append(x)
    return "/".join(parts)


def _link(A: Arch, known: dict, pkg_name: str):
    files = {n["file"] for n in A.nodes.values() if n["id"][:2] in ("J:", "D:", "P:")}
    by_file = {n["file"]: n["id"] for n in A.nodes.values() if n["id"][:2] in ("J:", "D:", "P:")}
    alias = sorted({f.split("/")[0] for f in files if f.startswith(("src/",))}) and ["src", ""] or [""]
    py_mods = {}
    for f in files:
        if f.endswith(".py"):
            mod = f[:-3].replace("/", ".")
            py_mods[mod] = by_file[f]
            py_mods[mod.split(".", 1)[-1]] = by_file[f]
            if mod.endswith(".__init__"):
                py_mods[mod[:-9]] = by_file[f]
    for n in list(A.nodes.values()):
        imps = n.pop("_imports", None)
        if imps is None:
            continue
        if n["id"].startswith("J:"):
            for spec in imps:
                t = _resolve_js(n["file"], spec, files, alias)
                if t and t in by_file:
                    A.edge(n["id"], by_file[t], "uses")
        elif n["id"].startswith("D:"):
            for spec in imps:
                if spec.startswith("package:" + pkg_name + "/") if pkg_name else False:
                    t = "lib/" + spec.split("/", 1)[1]
                    t = next((f for f in files if f.endswith(t)), None)
                elif not spec.startswith(("package:", "dart:")):
                    t = _clean((Path(n["file"]).parent / spec).as_posix())
                else:
                    t = None
                if t and t in by_file:
                    A.edge(n["id"], by_file[t], "uses")
        elif n["id"].startswith("P:"):
            for frm, names, imp in imps:
                mod = frm or imp
                if not mod:
                    continue
                cand = [mod]
                if frm:
                    cand += [frm + "." + x.strip(" ()") for x in names.split(",")]
                base_pkg = ".".join(n["file"][:-3].split("/")[:-1])
                if mod.startswith("."):
                    cand.append(base_pkg + mod if mod != "." else base_pkg)
                else:
                    cand.append((base_pkg + "." + mod) if base_pkg else mod)
                for c in cand:
                    c = c.strip(".")
                    if c in py_mods:
                        A.edge(n["id"], py_mods[c], "uses")
                        break
    # Java / Dart : références par nom de classe
    for n in list(A.nodes.values()):
        refs = n.pop("_refs", None)
        jimp = n.pop("_jimp", set())
        if not refs:
            continue
        for r in refs:
            targets = [t for t in known.get(r, []) if t != n["id"]]
            if len(targets) > 1:
                # nom en double : on ne relie que ce qui est importé ou dans le même dossier
                d = str(Path(n["file"]).parent)
                targets = [t for t in targets if str(Path(A.nodes[t]["file"]).parent) == d
                           or any(A.nodes[t]["file"].endswith(j + ".java") or A.nodes[t]["file"].endswith(j + ".kt") for j in jimp)]
                if n["id"].startswith("D:"):
                    targets = []  # Dart : les imports sont déjà reliés plus haut
            for t in targets:
                if t != n["id"]:
                    tn = A.nodes[t]
                    if n["id"].startswith("C:") and tn["group"] and n["group"] and tn["group"] != n["group"] and tn["type"] not in ("entité", "modèle"):
                        continue
                    A.edge(n["id"], t, "uses")
    # repository -> entité -> table
    for n in A.nodes.values():
        ent = n.pop("_entity", None)
        if ent:
            for t in known.get(ent, []):
                A.edge(n["id"], t, "uses")
            for t in A.tables.values():
                if t.get("entity") == ent:
                    A.edge(n["id"], "T:" + t["name"].lower(), "reads", "déduit")
                    A.edge(n["id"], "T:" + t["name"].lower(), "writes", "déduit")
    # ORM Python : Product.objects.filter(...) , session.query(User)
    ent_tbl = {t.get("entity") or "": "T:" + t["name"].lower() for t in A.tables.values()}
    for t in A.tables.values():
        if t["source"] == "sqlalchemy":
            ent_tbl.setdefault(t["name"].capitalize(), "T:" + t["name"].lower())
    for n in A.nodes.values():
        for cls, op in n.pop("_orm", []):
            tid = ent_tbl.get(cls)
            if tid:
                A.edge(n["id"], tid, "writes" if op in ("create", "update", "delete", "add", "bulk_create", "get_or_create", "update_or_create") else "reads", "code")
    # clés étrangères JPA (par classe)
    ent2table = {t.get("entity"): t["name"] for t in A.tables.values() if t.get("entity")}
    for t in A.tables.values():
        for c in t.pop("_fk_classes", []):
            if c in ent2table and ent2table[c] not in t["fks"]:
                t["fks"].append(ent2table[c])
    for t in A.tables.values():
        for fk in t["fks"]:
            if fk.lower() in A.tables:
                A.edge("T:" + t["name"].lower(), "T:" + fk.lower(), "fk", "code")
    # appels HTTP -> routes
    for c in A.calls:
        best = None
        for r in A.routes:
            if r["node"] == c["from"]:
                continue
            if c.get("target") and r.get("group") and c["target"].lower() not in r["group"].lower():
                continue
            if (_path_match(c["path"], r["norm"]) or r.get("prefix") and c["path"].startswith(r["norm"].rstrip("/"))) and (r["method"] in ("ANY", c["method"]) or c["method"] in r["method"] or c["method"] == "GET" and c["raw"] == ""):
                best = r
                break
        c["route"] = f"{best['method']} {best['path']}" if best else ""
        if best:
            A.edge(c["from"], best["node"], "http", "déduit", f"{c['method']} {c['path']}")


def _path_match(a: str, b: str) -> bool:
    if a == b:
        return True
    pa, pb = a.strip("/").split("/"), b.strip("/").split("/")
    # tolère un préfixe /api ou un préfixe de service (gateway)
    pref = {"api", "v1", "v2", "rest"}
    cands = [(pa, pb)]
    if pa and pa[0] in pref:
        cands.append((pa[1:], pb))
    if pb and pb[0] in pref:
        cands.append((pa, pb[1:]))
    for x, y in cands:
        if len(x) == len(y) and x and all(p == q or p == "*" or q == "*" for p, q in zip(x, y)) \
                and any(p == q and p != "*" for p, q in zip(x, y)):
            return True
    return False


# ---------------------------------------------------------------- projet
def analyse(name: str, root: Path) -> dict:
    A = Arch(name, root)
    files = _files(root)
    modules = sorted({f.parent.relative_to(root).as_posix() for f in files if f.name in ("pom.xml", "build.gradle", "build.gradle.kts", "package.json", "pubspec.yaml")} - {"."})
    known: dict[str, list] = {}
    pkg_name = ""
    texts = {}
    for f in files:
        txt = _read(f)
        if not txt:
            continue
        rel = f.relative_to(root).as_posix()
        if f.name in MANIFESTS:
            _scan_manifest(A, f, txt)
            if f.name == "pubspec.yaml" and not pkg_name:
                mm = re.search(r"^name:\s*(\w+)", txt, re.M)
                pkg_name = mm.group(1) if mm else ""
            continue
        if f.name in CONFIGS and f.suffix != ".py":
            _scan_config(A, f, txt)
            continue
        if f.name == "settings.py":
            _scan_config(A, f, txt)
        texts[rel] = txt
    # SQL et Prisma d'abord : les tables connues aident à repérer les requêtes
    for rel, txt in texts.items():
        if rel.endswith(".sql"):
            _scan_sql(A, rel, txt)
        elif rel.endswith(".prisma"):
            _scan_prisma(A, rel, txt)
    for rel, txt in texts.items():
        if rel.endswith(".sql"):
            _scan_sql_funcs(A, rel, txt)
    _find_wrappers(A, texts)
    gen_dirs = {str(Path(r).parent) for r, t in texts.items() if r.endswith(".html")
                and re.search(r"generated by javadoc|<meta name=\"generator\" content=\"(javadoc|sphinx|mkdocs|doxygen|pdoc)", t[:3000], re.I)}
    for rel in list(texts):
        n = Path(rel).name.lower()
        if any(rel.startswith(d + "/") for d in gen_dirs if d != ".") or n.endswith(".min.js") or n.startswith(("jquery", "bootstrap.")):
            del texts[rel]
    for rel, txt in texts.items():
        g = _module_of(Path(rel), modules)
        if rel.endswith((".java", ".kt")):
            if "/test/" in rel:
                continue
            _scan_java(A, rel, _strip_c(txt), g, known)
        elif rel.endswith(".py"):
            _scan_python(A, rel, _strip_py(txt), g)
        elif rel.endswith((".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue", ".svelte")):
            _scan_js(A, rel, _strip_c(txt), g)
        elif rel.endswith(".dart"):
            _scan_dart(A, rel, txt, g, known)
        elif rel.endswith(".html"):
            if pkg_name and rel.startswith("web/"):
                continue
            if re.search(r"generated by javadoc|<meta name=\"generator\" content=\"(javadoc|sphinx|mkdocs|doxygen|pdoc)", txt[:3000], re.I):
                continue
            if "<script" in txt or "<form" in txt or "<body" in txt:
                nid = A.node("H:" + rel, Path(rel).name, "ui", "page", rel, 1, "", g)
                _http_calls(A, nid, rel, txt)
                _db_refs(A, nid, rel, txt)
                A.nodes[nid]["_imports"] = []
    # Django : préfixe des include()
    for prefix, mod in A.includes:
        f = mod.replace(".", "/") + ".py"
        for r in A.routes:
            if r["file"].endswith(f) and r["handler"] != "include":
                r["path"] = "/" + (prefix.strip("/") + "/" + r["path"].lstrip("/")).strip("/") + ("/" if r["path"].endswith("/") else "")
                r["norm"] = _norm_path(r["path"])
    # Supabase : functions.invoke('nom') -> supabase/functions/nom/index.ts
    for nid, fn, rel, line in A.invokes:
        tgt = next((n["id"] for n in A.nodes.values() if re.search(r"(^|/)functions/" + re.escape(fn) + r"/index\.(t|j)s$", n["file"])), None)
        if tgt:
            A.nodes[tgt].update(layer="api", type="fonction Edge", label=fn)
        else:
            tgt = A.node("E:" + fn, fn, "api", "fonction Edge", rel, line)
        A.edge(nid, tgt, "http", "code", f"invoke {fn}")
    _link(A, known, pkg_name)
    # Thymeleaf : contrôleur MVC -> templates
    for n in list(A.nodes.values()):
        if n["id"].startswith("C:") and n["type"] == "contrôleur":
            txt = texts.get(n["file"], "")
            for tpl in set(re.findall(r"return\s+\"([\w/\-]+)\"\s*;", txt)):
                for h in A.nodes.values():
                    if h["id"].startswith("H:") and h["file"].endswith("templates/" + tpl + ".html"):
                        A.edge(n["id"], h["id"], "renders", "code")
    return _finish(A, len(files))


def _finish(A: Arch, nfiles: int) -> dict:
    nodes = list(A.nodes.values())
    # « Vue » des groupes : un microservice = un groupe
    deg = defaultdict(int)
    for e in A.edges.values():
        deg[e["from"]] += 1
        deg[e["to"]] += 1
    # on retire les modules isolés sans intérêt pour garder un schéma lisible
    with_routes = {r["node"] for r in A.routes}
    keep = [n for n in nodes if not (n["type"] == "module" and deg[n["id"]] == 0 and len(nodes) > 25 and n["id"] not in with_routes)]
    ids = {n["id"] for n in keep}
    edges = [e for e in A.edges.values() if e["from"] in ids and e["to"] in ids]
    by_layer = defaultdict(int)
    for n in keep:
        by_layer[n["layer"]] += 1
    has_ui = by_layer["ui"] > 0
    has_back = by_layer["api"] > 0 or any(s in A.stack["back"] for s in ("Spring Boot", "FastAPI", "Flask", "Django", "Express", "NestJS"))
    has_db = bool(A.tables) or bool(A.engines)
    if has_ui and has_back:
        kind = "full-stack"
    elif has_ui and has_db:
        kind = "application avec base"
    elif has_ui:
        kind = "interface seule"
    elif has_back:
        kind = "backend"
    elif nodes:
        kind = "scripts / bibliothèque"
    else:
        kind = "vide"
    front = sorted(A.stack["front"])
    back = sorted(A.stack["back"])
    db = sorted(set(A.stack["db"]) | set(A.engines))
    parts = []
    if front:
        parts.append("interface " + ", ".join(front[:3]))
    if back:
        parts.append("backend " + ", ".join(back[:3]))
    if db:
        parts.append("données " + ", ".join(db[:3]))
    summary = (kind[0].upper() + kind[1:]) + (" : " + " ; ".join(parts) if parts else "")
    if kind == "scripts / bibliothèque":
        A.notes.append("Pas d'interface ni de backend repérés : le rapport liste seulement les modules et leurs dépendances.")
    if A.calls and not any(c.get("route") for c in A.calls) and A.routes:
        A.notes.append("Des appels HTTP existent mais aucun ne correspond à une route du projet : ils visent sans doute un service externe.")
    groups = sorted({n["group"] for n in keep if n["group"]})
    for t in A.tables.values():
        t.pop("entity", None) if False else None
    tables = sorted(A.tables.values(), key=lambda t: t["name"].lower())
    # Clés étrangères implicites : une colonne « user_id » ou « userId » vers la table « user »/« users »,
    # seulement quand le nom correspond exactement à une table du projet.
    by_name = {t["name"].lower(): t["name"] for t in tables}
    for t in tables:
        for c in t["columns"]:
            m = re.match(r"(.+?)_?id$", c, re.I)
            if not m or c.lower() == "id":
                continue
            base = m.group(1).rstrip("_").lower()
            target = next((by_name[k] for k in (base, base + "s", base + "es") if k in by_name), None)
            if target and target != t["name"] and target not in t["fks"]:
                t["fks"].append(target)
    for t in tables:
        tid = "T:" + t["name"].lower()
        t["readers"] = sorted({A.nodes[e["from"]]["label"] for e in edges if e["to"] == tid and e["kind"] == "reads"})
        t["writers"] = sorted({A.nodes[e["from"]]["label"] for e in edges if e["to"] == tid and e["kind"] == "writes"})
        t["columns"] = t["columns"][:40]
    return {
        "name": A.name, "kind": kind, "summary": summary, "files": nfiles,
        "stack": {"front": front, "back": back, "db": db},
        "engines": [{"name": k, "evidence": v} for k, v in sorted(A.engines.items())],
        "nodes": keep, "edges": edges, "groups": groups,
        "routes": sorted(A.routes, key=lambda r: (r["group"], r["path"], r["method"])),
        "calls": [{k: v for k, v in c.items() if k != "target"} for c in A.calls][:300],
        "tables": tables, "notes": A.notes,
        "counts": {"ui": by_layer["ui"], "api": by_layer["api"], "service": by_layer["service"], "data": by_layer["data"],
                   "db": by_layer["db"], "routes": len(A.routes), "tables": len(A.tables), "links": len(edges)},
    }


def analyse_all(root: Path, log=print) -> dict:
    from . import config as cfgmod
    from .index import project_root
    _, projects = cfgmod.load(root)
    out = {}
    for p in projects:
        if p.reference:
            continue
        pr = project_root(root, p)
        if not pr.exists():
            continue
        try:
            out[p.name] = analyse(p.name, pr)
        except Exception as e:  # un projet illisible ne bloque pas les autres
            log(f"  architecture {p.name} : {e}")
    return out


def to_markdown(a: dict) -> str:
    L = [f"# Architecture de {a['name']}", "", a["summary"], ""]
    st = a["stack"]
    for k, t in (("front", "Interface"), ("back", "Backend"), ("db", "Données")):
        if st[k]:
            L.append(f"- **{t}** : {', '.join(st[k])}")
    c = a["counts"]
    L += ["", f"{c['ui']} éléments d'interface, {c['routes']} routes, {c['service']} services, {c['tables']} tables ou collections, {c['links']} liaisons.", ""]
    names = {n["id"]: n for n in a["nodes"]}
    for key, title in LAYERS[:4]:
        ns = [n for n in a["nodes"] if n["layer"] == key]
        if not ns:
            continue
        L += [f"## {title}", ""]
        for n in ns:
            uses = [names[e["to"]]["label"] for e in a["edges"] if e["from"] == n["id"] and e["to"] in names]
            L.append(f"- **{n['label']}** ({n['type']}{', ' + n['group'] if n['group'] else ''}) `{n['file']}:{n['line']}`" + (f" → {', '.join(sorted(set(uses))[:12])}" if uses else ""))
        L.append("")
    if a["routes"]:
        L += ["## Routes", "", "| Méthode | Chemin | Gestionnaire | Fichier |", "|---|---|---|---|"]
        for r in a["routes"]:
            L.append(f"| {r['method']} | `{r['path']}` | {r['handler']} | `{r['file']}:{r['line']}` |")
        L.append("")
    if a["tables"]:
        L += ["## Base de données", ""]
        if a["engines"]:
            L.append("Moteurs : " + ", ".join(e["name"] for e in a["engines"]))
            L.append("")
        for t in a["tables"]:
            L.append(f"- **{t['name']}** ({t['kind']}, {t['source']}) `{t['file']}:{t['line']}`")
            if t["columns"]:
                L.append(f"  - colonnes : {', '.join(t['columns'][:20])}")
            if t["fks"]:
                L.append(f"  - relations : {', '.join(t['fks'])}")
            if t["readers"]:
                L.append(f"  - lue par : {', '.join(t['readers'][:12])}")
            if t["writers"]:
                L.append(f"  - écrite par : {', '.join(t['writers'][:12])}")
        L.append("")
    fns = [n for n in a["nodes"] if n["type"] == "fonction SQL"]
    if fns:
        L += ["## Fonctions SQL (rpc)", ""]
        for n in fns:
            by = sorted({names[e["from"]]["label"] for e in a["edges"] if e["to"] == n["id"] and e["from"] in names})
            tw = sorted({names[e["to"]]["label"] + (" (écrit)" if e["kind"] == "writes" else "") for e in a["edges"] if e["from"] == n["id"] and e["to"] in names})
            L.append(f"- **{n['label']}** `{n['file']}:{n['line']}`" + (f" ; appelée par {', '.join(by[:10])}" if by else "") + (f" ; touche {', '.join(tw[:10])}" if tw else ""))
        L.append("")
    http = [cl for cl in a["calls"] if cl.get("route")]
    if http:
        L += ["## Appels de l'interface vers l'API", ""]
        for cl in http[:60]:
            L.append(f"- {names.get(cl['from'], {}).get('label', '?')} → {cl['route']} (`{cl['file']}:{cl['line']}`, déduit du chemin)")
        L.append("")
    for n in a["notes"]:
        L.append(f"> {n}")
    return "\n".join(L).rstrip() + "\n"
