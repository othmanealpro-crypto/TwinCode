"""Lecture de `twincode.toml` : tes projets et les réglages."""
from __future__ import annotations

import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Project:
    name: str
    repo: str | None = None       # URL git ou owner/nom GitHub
    path: str | None = None       # dossier local (prioritaire si présent)
    branch: str | None = None
    tags: tuple[str, ...] = ()
    skip: tuple[str, ...] = ()
    reference: bool = False       # dépôt externe ajouté par `twincode explore`
    exclude: bool = False         # gardé dans la liste mais jamais indexé

    def clone_url(self) -> str | None:
        if not self.repo:
            return None
        if "://" in self.repo or self.repo.startswith("git@"):
            return self.repo
        return f"https://github.com/{self.repo}.git"


CONFIG_NAME = "twincode.toml"


def home() -> Path:
    env = os.environ.get("TWINCODE_HOME")
    if env:
        return Path(env).expanduser().resolve()
    here = Path.cwd()
    for p in [here, *here.parents]:
        if (p / CONFIG_NAME).exists():
            return p
    return Path(__file__).resolve().parent.parent


def config_file(root: Path) -> Path:
    return root / CONFIG_NAME


def load(root: Path | None = None) -> tuple[dict, list[Project]]:
    root = root or home()
    cfg_path = config_file(root)
    if not cfg_path.exists():
        cfg_path = root / "twincode.example.toml"   # réglages par défaut, aucun projet
    data = tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    projects = [Project(name=p["name"], repo=p.get("repo"), path=p.get("path"),
                        branch=p.get("branch"), tags=tuple(p.get("tags", [])),
                        skip=tuple(p.get("skip", [])), exclude=bool(p.get("exclude", False)))
                for p in data.get("project", [])]
    refs_file = root / "references.toml"
    if refs_file.exists():
        for p in tomllib.loads(refs_file.read_text()).get("project", []):
            projects.append(Project(name=p["name"], repo=p.get("repo"),
                                    tags=tuple(p.get("tags", [])), reference=True))
    settings = data.get("settings", {})
    settings.setdefault("embeddings", {})
    return settings, projects


def set_excluded(root: Path, name: str, excluded: bool) -> bool:
    """Ajoute ou retire `exclude = true` dans le bloc [[project]] de ce projet. Faux si introuvable."""
    cfg = config_file(root)
    if not cfg.exists():
        return False
    blocks = re.split(r"(?m)^(?=\[\[project\]\]\s*$)", cfg.read_text())
    name_re = re.compile(r"""(?m)^name\s*=\s*["']%s["']\s*$""" % re.escape(name))
    for i, b in enumerate(blocks):
        if not b.startswith("[[project]]") or not name_re.search(b):
            continue
        b = re.sub(r"(?m)^exclude\s*=.*(?:\n|$)", "", b)
        if excluded:
            b = re.sub(r"(?m)^(name\s*=.*\n)", r"\1exclude = true\n", b, count=1)
        blocks[i] = b
        cfg.write_text("".join(blocks))
        return True
    return False
