"""Découpe le code source en symboles (fonctions, méthodes, classes).

Python est analysé avec `ast`. Java, Dart, JavaScript, TypeScript, Kotlin et le
JavaScript inclus dans les pages HTML sont analysés par un extracteur léger qui
repère les signatures et suit les accolades. Pas de dépendance externe.
"""
from __future__ import annotations

import ast
import fnmatch
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

LANG_BY_EXT = {
    ".py": "python", ".java": "java", ".kt": "kotlin", ".dart": "dart",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript", ".html": "html",
}
SKIP_DIRS = {
    ".git", "node_modules", "build", "dist", "target", ".dart_tool", ".idea",
    "__pycache__", ".venv", "venv", "env", ".gradle", "Pods", "ios", "android",
    "macos", "windows", "linux", "web", ".next", "coverage", "vendor",
    "graphify-out", "workspace",
}
MAX_FILE_BYTES = 400_000
IGNORE_FILE = ".twincodeignore"   # à la racine d'un projet : un motif par ligne, comme .gitignore

# Secrets écrits en dur : remplacés par ••• avant l'indexation (le projet lui-même n'est pas touché)
MASK = "•••"
_SECRET_TOKENS = re.compile(
    r"sk-(?:proj-|ant-)?[A-Za-z0-9_\-]{16,}"          # OpenAI, Anthropic
    r"|(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"    # Stripe
    r"|AKIA[0-9A-Z]{16}"                               # AWS
    r"|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|xox[abprs]-[A-Za-z0-9\-]{10,}"                  # Slack
    r"|AIza[0-9A-Za-z_\-]{35}"                         # Google
    r"|eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"  # JWT (clés Supabase…)
)
_SECRET_ASSIGN = re.compile(
    r"""((?:password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?key|auth[_-]?token|token|private[_-]?key|client[_-]?secret)\w*["']?\s*[:=]>?\s*)(["'])([^"'\n]{6,})\2""",
    re.IGNORECASE)
_URL_CREDS = re.compile(r"(\b[a-z][a-z0-9+.\-]*://[^/\s:@\"']+:)([^@\s/\"']+)(@)", re.IGNORECASE)
_PEM = re.compile(r"(-----BEGIN [A-Z ]*PRIVATE KEY-----)(.*?)(-----END [A-Z ]*PRIVATE KEY-----)", re.DOTALL)


def mask_secrets(src: str) -> str:
    """Remplace les clés, jetons et mots de passe écrits en dur par •••, sans changer le nombre de lignes."""
    src = _PEM.sub(lambda m: m.group(1) + "\n" * m.group(2).count("\n") + MASK + m.group(3), src)
    src = _SECRET_TOKENS.sub(MASK, src)
    src = _URL_CREDS.sub(lambda m: m.group(1) + MASK + m.group(3), src)
    return _SECRET_ASSIGN.sub(lambda m: m.group(1) + m.group(2) + MASK + m.group(2), src)


def load_ignore(root: Path) -> list[str]:
    f = root / IGNORE_FILE
    if not f.is_file():
        return []
    return [l.strip().strip("/") for l in f.read_text(errors="replace").splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def ignored(rel: str, patterns: list[str]) -> bool:
    """`rel` (chemin relatif, avec /) correspond-il à un motif de .twincodeignore ?"""
    parts = rel.split("/")
    for pat in patterns:
        if fnmatch.fnmatch(rel, pat) or rel.startswith(pat + "/"):
            return True
        if "/" not in pat and any(fnmatch.fnmatch(part, pat) for part in parts):
            return True
    return False

KEYWORDS = {
    "if", "for", "while", "switch", "catch", "return", "new", "else", "do",
    "try", "synchronized", "super", "this", "throw", "await", "async", "function",
    "typeof", "sizeof", "assert", "with", "yield", "case", "in", "of", "on",
    "foreach", "using", "lock", "when", "print", "require", "import", "export",
}


@dataclass
class Symbol:
    id: str
    project: str
    file: str
    lang: str
    kind: str            # function | method | class
    name: str
    qualname: str
    signature: str
    doc: str
    start: int
    end: int
    code: str
    calls: list[str] = field(default_factory=list)

    @property
    def lines(self) -> int:
        return self.end - self.start + 1

    def to_dict(self) -> dict:
        d = asdict(self)
        d["lines"] = self.lines
        return d


CALL_RE = re.compile(r"\b([A-Za-z_]\w*)\s*\(")


def _calls(code: str, own: str) -> list[str]:
    seen = []
    for m in CALL_RE.finditer(code):
        n = m.group(1)
        if n not in KEYWORDS and n != own and n not in seen:
            seen.append(n)
    return seen


# ---------------------------------------------------------------- Python
def _extract_python(project: str, rel: str, src: str) -> list[Symbol]:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    lines = src.splitlines()
    out: list[Symbol] = []

    def visit(node, parents: list[str]):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                is_cls = isinstance(child, ast.ClassDef)
                start = child.lineno
                if getattr(child, "decorator_list", None):
                    start = min([d.lineno for d in child.decorator_list] + [start])
                end = getattr(child, "end_lineno", start) or start
                code = "\n".join(lines[start - 1:end])
                qual = ".".join(parents + [child.name])
                if is_cls:
                    kind, sig = "class", f"class {child.name}"
                else:
                    kind = "method" if parents and parents[-1][:1].isupper() else "function"
                    try:
                        args = ast.unparse(child.args)
                    except Exception:
                        args = "..."
                    ret = ""
                    if child.returns is not None:
                        try:
                            ret = " -> " + ast.unparse(child.returns)
                        except Exception:
                            pass
                    prefix = "async def" if isinstance(child, ast.AsyncFunctionDef) else "def"
                    sig = f"{prefix} {child.name}({args}){ret}"
                out.append(Symbol(
                    id=f"{project}:{rel}:{qual}", project=project, file=rel,
                    lang="python", kind=kind, name=child.name, qualname=qual,
                    signature=sig, doc=(ast.get_docstring(child) or "")[:500],
                    start=start, end=end, code=code,
                    calls=[] if is_cls else _calls(code, child.name),
                ))
                visit(child, parents + [child.name])
    visit(tree, [])
    return out


# ---------------------------------------------------------- C-like langs
CLASS_RE = re.compile(
    r"\b(class|interface|enum|record|mixin|extension|object)\s+([A-Za-z_]\w*)[^{;]*\{")
# nom( ... ) [modificateurs] {   ou   nom( ... ) =>
FUNC_RE = re.compile(r"(?<![\w.$])([A-Za-z_$][\w$]*)\s*(?:<[^<>()]*>)?\s*\(")
ARROW_ASSIGN_RE = re.compile(
    r"\b(?:const|let|var|final)?\s*([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?"
    r"(?:\([^()]*\)|[A-Za-z_$][\w$]*)\s*=>")


def _mask(src: str) -> str:
    """Remplace commentaires et chaînes par des espaces, en gardant les positions."""
    out = list(src)
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        two = src[i:i + 2]
        if two == "//":
            j = src.find("\n", i)
            j = n if j == -1 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        elif two == "/*":
            j = src.find("*/", i + 2)
            j = n if j == -1 else j + 2
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        elif c in "\"'`":
            q = c
            triple = src[i:i + 3] == q * 3
            end_tok = q * 3 if triple else q
            j = i + len(end_tok)
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src.startswith(end_tok, j):
                    j += len(end_tok)
                    break
                if src[j] == "\n" and not triple and q != "`":
                    break
                j += 1
            for k in range(i + 1, min(j, n) - 1):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def _match(masked: str, i: int, open_c: str, close_c: str) -> int:
    depth = 0
    for j in range(i, len(masked)):
        if masked[j] == open_c:
            depth += 1
        elif masked[j] == close_c:
            depth -= 1
            if depth == 0:
                return j
    return -1


def _line_of(offsets: list[int], pos: int) -> int:
    lo, hi = 0, len(offsets) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if offsets[mid] <= pos:
            lo = mid
        else:
            hi = mid - 1
    return lo + 1


def _leading_doc(src_lines: list[str], line: int) -> str:
    doc = []
    i = line - 2
    while i >= 0:
        s = src_lines[i].strip()
        if s.startswith(("//", "*", "/*", "///")) or s.endswith("*/"):
            doc.append(s.lstrip("/*").strip())
            i -= 1
        elif s.startswith("@"):
            i -= 1
        else:
            break
    return " ".join(reversed([d for d in doc if d]))[:500]


def _extract_clike(project: str, rel: str, src: str, lang: str,
                   line_offset: int = 0) -> list[Symbol]:
    masked = _mask(src)
    offsets = [0] + [m.end() for m in re.finditer("\n", src)]
    src_lines = src.splitlines()
    spans: list[tuple[int, int, str, str, str]] = []  # (start,end,kind,name,sig)

    for m in CLASS_RE.finditer(masked):
        brace = m.end() - 1
        close = _match(masked, brace, "{", "}")
        if close != -1:
            sig = " ".join(src[m.start():brace].split())
            spans.append((m.start(), close, "class", m.group(2), sig))

    for m in FUNC_RE.finditer(masked):
        name = m.group(1)
        if name in KEYWORDS:
            continue
        paren = masked.find("(", m.start())
        pclose = _match(masked, paren, "(", ")")
        if pclose == -1:
            continue
        rest = masked[pclose + 1:pclose + 200]
        mm = re.match(r"\s*(?::\s*[\w<>\[\]|?., ]+?)?\s*(?:async\*?|sync\*|throws\s+[\w.,\s]+|const)?\s*(\{|=>)", rest)
        if not mm:
            continue
        # Exclut les appels du type `foo(x) {` précédés d'un mot-clé de contrôle
        before = masked[max(0, m.start() - 12):m.start()]
        if re.search(r"\b(new|return|else|await|throw)\s*$", before):
            continue
        # Une déclaration commence une instruction : rien d'autre qu'un type/modificateur devant.
        line_start = masked.rfind("\n", 0, m.start()) + 1
        prefix = masked[line_start:m.start()].strip()
        if prefix and not re.fullmatch(
                r"(?:[@\w<>\[\]?,.$ ]|\bfunction\b)*", prefix):
            continue
        if re.search(r"[=(,:]\s*$", prefix):
            continue
        tok = mm.group(1)
        body_start = pclose + 1 + mm.start(1)
        if tok == "{":
            end = _match(masked, body_start, "{", "}")
        else:
            semi = masked.find(";", body_start)
            end = semi if semi != -1 else body_start
        if end == -1:
            continue
        sig_start = line_start
        sig = " ".join(src[sig_start:body_start].split()).rstrip("{= >").strip()
        spans.append((sig_start, end, "function", name, sig[:300]))

    for m in ARROW_ASSIGN_RE.finditer(masked):
        arrow = masked.find("=>", m.start())
        after = masked[arrow + 2:].lstrip()
        start_body = arrow + 2 + (len(masked[arrow + 2:]) - len(after))
        if after.startswith("{"):
            end = _match(masked, start_body, "{", "}")
        else:
            semi = masked.find(";", start_body)
            nl = masked.find("\n", start_body)
            end = min(x for x in (semi, nl, len(masked) - 1) if x != -1)
        if end == -1:
            continue
        sig = " ".join(src[m.start():arrow + 2].split())
        spans.append((m.start(), end, "function", m.group(1), sig[:300]))

    # dédoublonnage (même nom + même début)
    uniq = {}
    for s in spans:
        uniq.setdefault((s[0], s[3]), s)
    spans = sorted(uniq.values(), key=lambda s: (s[0], -s[1]))

    out = []
    for st, en, kind, name, sig in spans:
        parents = [p for p in spans if p[2] == "class" and p[0] < st and p[1] >= en and p is not None]
        parent_names = [p[3] for p in sorted(parents, key=lambda p: p[0])]
        if kind == "function" and parent_names:
            kind = "method"
        if kind == "function" and name[:1].isupper() and lang in ("java", "dart", "kotlin") and parent_names and name == parent_names[-1]:
            kind = "constructor"
        qual = ".".join(parent_names + [name])
        l1, l2 = _line_of(offsets, st), _line_of(offsets, en)
        code = "\n".join(src_lines[l1 - 1:l2])
        out.append(Symbol(
            id=f"{project}:{rel}:{qual}@{l1 + line_offset}", project=project, file=rel,
            lang=lang, kind=kind, name=name, qualname=qual, signature=sig,
            doc=_leading_doc(src_lines, l1), start=l1 + line_offset,
            end=l2 + line_offset, code=code,
            calls=[] if kind == "class" else _calls(code[len(sig):] if len(code) > len(sig) else code, name),
        ))
    return out


SCRIPT_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)


def _extract_html(project: str, rel: str, src: str) -> list[Symbol]:
    out = []
    for m in SCRIPT_RE.finditer(src):
        body = m.group(1)
        if not body.strip():
            continue
        off = src.count("\n", 0, m.start(1))
        out += _extract_clike(project, rel, body, "javascript", line_offset=off)
    return out


def extract_file(project: str, root: Path, path: Path, mask: bool = True) -> list[Symbol]:
    lang = LANG_BY_EXT.get(path.suffix.lower())
    if not lang or path.stat().st_size > MAX_FILE_BYTES:
        return []
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    rel = path.relative_to(root).as_posix()
    if mask:
        src = mask_secrets(src)
    if lang == "python":
        return _extract_python(project, rel, src)
    if lang == "html":
        return _extract_html(project, rel, src)
    return _extract_clike(project, rel, src, lang)


def iter_source_files(root: Path, extra_skip: set[str] | None = None):
    skip = SKIP_DIRS | (extra_skip or set())
    patterns = load_ignore(root)
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if any(part in skip for part in rel.parts[:-1]):
            continue
        if patterns and ignored(rel.as_posix(), patterns):
            continue
        if p.is_file() and p.suffix.lower() in LANG_BY_EXT:
            if p.name.endswith((".min.js", ".g.dart", ".freezed.dart")):
                continue
            yield p


def extract_project(project: str, root: Path, extra_skip: set[str] | None = None,
                    mask: bool = True) -> list[Symbol]:
    syms = []
    for p in iter_source_files(root, extra_skip):
        syms += extract_file(project, root, p, mask)
    return syms
