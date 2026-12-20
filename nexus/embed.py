"""Calcule les vecteurs (embeddings) qui servent aux « connexions neuronales ».

Trois moteurs, choisis automatiquement dans cet ordre si `backend = "auto"` :
  1. ollama    : un modèle local servi par Ollama (ex. nomic-embed-text, mxbai-embed-large)
  2. fastembed : un petit modèle ONNX local (BAAI/bge-small-en-v1.5 par défaut)
  3. lsa       : TF-IDF + SVD (analyse sémantique latente), sans téléchargement
"""
from __future__ import annotations

import json
import os
import re
import urllib.request

import numpy as np

SPLIT_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")


def split_identifiers(text: str) -> str:
    """`getPatientById` -> `get patient by id` pour que le sens ressorte."""
    words = []
    for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        for part in tok.split("_"):
            words += [w.lower() for w in SPLIT_RE.findall(part)]
    return " ".join(words)


def symbol_text(sym: dict, max_code: int = 1200) -> str:
    head = f"{sym['kind']} {sym['qualname']} ({sym['lang']}, {sym['file']})"
    parts = [head, sym["signature"], sym.get("doc", ""),
             split_identifiers(sym["qualname"] + " " + sym["signature"]),
             sym["code"][:max_code]]
    return "\n".join(p for p in parts if p)


class Embedder:
    name = "base"

    def fit(self, texts: list[str]):
        return self

    def encode(self, texts: list[str]) -> np.ndarray:
        raise NotImplementedError

    def encode_query(self, texts: list[str]) -> np.ndarray:
        """Encode une requête de recherche (certains modèles veulent un préfixe différent)."""
        return self.encode(texts)

    def state(self) -> dict:
        return {"backend": self.name}


def _norm(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype=np.float32)
    n = np.linalg.norm(m, axis=1, keepdims=True)
    n[n == 0] = 1
    return m / n


class OllamaEmbedder(Embedder):
    name = "ollama"

    def __init__(self, model="nomic-embed-text", url=None):
        self.model = model
        self.url = (url or os.environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")

    def available(self) -> bool:
        try:
            with urllib.request.urlopen(self.url + "/api/tags", timeout=2) as r:
                tags = json.load(r)
            names = {m["name"].split(":")[0] for m in tags.get("models", [])}
            return self.model.split(":")[0] in names
        except Exception:
            return False

    def _prefix(self, kind):
        m = self.model.lower()
        if "nomic" in m:
            return "search_query: " if kind == "q" else "search_document: "
        if "mxbai" in m and kind == "q":
            return "Represent this sentence for searching relevant passages: "
        return ""

    def encode_query(self, texts):
        return self._raw([self._prefix("q") + t for t in texts])

    def encode(self, texts):
        return self._raw([self._prefix("d") + t for t in texts])

    def _raw(self, texts):
        out = []
        for i in range(0, len(texts), 32):
            body = json.dumps({"model": self.model, "input": texts[i:i + 32]}).encode()
            req = urllib.request.Request(self.url + "/api/embed", body,
                                         {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                out += json.load(r)["embeddings"]
        return _norm(np.array(out))

    def state(self):
        return {"backend": self.name, "model": self.model}


class FastEmbedder(Embedder):
    name = "fastembed"

    def __init__(self, model="BAAI/bge-small-en-v1.5"):
        from fastembed import TextEmbedding  # import paresseux
        self.model = model
        self._m = TextEmbedding(model_name=model)

    def encode(self, texts):
        return _norm(np.array(list(self._m.embed(texts))))

    def encode_query(self, texts):
        if hasattr(self._m, "query_embed"):
            return _norm(np.array(list(self._m.query_embed(texts))))
        return self.encode(texts)

    def state(self):
        return {"backend": self.name, "model": self.model}


class LSAEmbedder(Embedder):
    """TF-IDF sur les mots du code + SVD. Rapide, déterministe, hors ligne."""
    name = "lsa"

    def __init__(self, dims=192):
        self.dims = dims

    def fit(self, texts):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        prepped = [split_identifiers(t) for t in texts]
        self.vec = TfidfVectorizer(sublinear_tf=True, min_df=1, max_df=0.6,
                                   ngram_range=(1, 2), max_features=40000)
        x = self.vec.fit_transform(prepped)
        k = max(2, min(self.dims, x.shape[0] - 1, x.shape[1] - 1))
        self.svd = TruncatedSVD(n_components=k, random_state=0).fit(x)
        return self

    def encode(self, texts):
        x = self.vec.transform([split_identifiers(t) for t in texts])
        return _norm(self.svd.transform(x))


def make_embedder(cfg: dict) -> Embedder:
    backend = cfg.get("backend", "auto")
    if backend in ("auto", "ollama"):
        o = OllamaEmbedder(cfg.get("ollama_model", "nomic-embed-text"), cfg.get("ollama_url"))
        if o.available():
            return o
        if backend == "ollama":
            raise SystemExit(f"Ollama ou le modèle {o.model} est introuvable sur {o.url}")
    if backend in ("auto", "fastembed"):
        try:
            return FastEmbedder(cfg.get("fastembed_model", "BAAI/bge-small-en-v1.5"))
        except Exception as e:  # pas installé ou modèle non téléchargeable
            if backend == "fastembed":
                raise SystemExit(f"fastembed indisponible : {e}")
    return LSAEmbedder(cfg.get("lsa_dims", 192))
