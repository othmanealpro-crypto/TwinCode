"""Lecture de `nox.toml` (ou de l'ancien `nexus.toml`) : la liste de tes projets et les réglages."""
from __future__ import annotations

import os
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
    reference: bool = False       # dépôt externe ajouté par `nox explore`

    def clone_url(self) -> str | None:
        if not self.repo:
            return None
        if "://" in self.repo or self.repo.startswith("git@"):
            return self.repo
        return f"https://github.com/{self.repo}.git"


def home() -> Path:
    env = os.environ.get("NOX_HOME") or os.environ.get("NEXUS_HOME")
    if env:
        return Path(env).expanduser().resolve()
    here = Path.cwd()
    for p in [here, *here.parents]:
        if (p / "nox.toml").exists() or (p / "nexus.toml").exists():
            return p
    return Path(__file__).resolve().parent.parent


def config_file(root: Path) -> Path:
    """`nox.toml`, ou l'ancien `nexus.toml` s'il est le seul présent."""
    new, old = root / "nox.toml", root / "nexus.toml"
    return old if old.exists() and not new.exists() else new


def load(root: Path | None = None) -> tuple[dict, list[Project]]:
    root = root or home()
    cfg_path = config_file(root)
    if not cfg_path.exists():
        cfg_path = root / "nox.example.toml"   # réglages par défaut, aucun projet
    data = tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    projects = [Project(name=p["name"], repo=p.get("repo"), path=p.get("path"),
                        branch=p.get("branch"), tags=tuple(p.get("tags", [])),
                        skip=tuple(p.get("skip", [])))
                for p in data.get("project", [])]
    refs_file = root / "references.toml"
    if refs_file.exists():
        for p in tomllib.loads(refs_file.read_text()).get("project", []):
            projects.append(Project(name=p["name"], repo=p.get("repo"),
                                    tags=tuple(p.get("tags", [])), reference=True))
    settings = data.get("settings", {})
    settings.setdefault("embeddings", {})
    return settings, projects
