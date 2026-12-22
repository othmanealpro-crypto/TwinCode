"""Lecture de `twincode.toml` (ou d'un ancien `nox.toml` / `nexus.toml`) : tes projets et les réglages."""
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
    reference: bool = False       # dépôt externe ajouté par `twincode explore`

    def clone_url(self) -> str | None:
        if not self.repo:
            return None
        if "://" in self.repo or self.repo.startswith("git@"):
            return self.repo
        return f"https://github.com/{self.repo}.git"


# Le nom actuel d'abord, puis les anciens noms (TwinCode, Project Nexus), lus tels quels.
CONFIG_NAMES = ("twincode.toml", "nox.toml", "nexus.toml")
ENV_HOMES = ("TWINCODE_HOME", "NOX_HOME", "NEXUS_HOME")


def home() -> Path:
    env = next((os.environ[v] for v in ENV_HOMES if os.environ.get(v)), None)
    if env:
        return Path(env).expanduser().resolve()
    here = Path.cwd()
    for p in [here, *here.parents]:
        if any((p / n).exists() for n in CONFIG_NAMES):
            return p
    return Path(__file__).resolve().parent.parent


def config_file(root: Path) -> Path:
    """`twincode.toml`, sinon un ancien `nox.toml` ou `nexus.toml` s'il existe (lu tel quel)."""
    for n in CONFIG_NAMES:
        if (root / n).exists():
            return root / n
    return root / CONFIG_NAMES[0]


def load(root: Path | None = None) -> tuple[dict, list[Project]]:
    root = root or home()
    cfg_path = config_file(root)
    if not cfg_path.exists():
        cfg_path = root / "twincode.example.toml"   # réglages par défaut, aucun projet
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
