from pathlib import Path

from twincode.index import Index, _is_test, build
from twincode.lexique import expand


def test_lexique():
    q = expand("supprimer son propre compte")
    assert q.startswith("supprimer son propre compte") and "delete" in q and "account" in q
    assert "password" in expand("Hasher un mot de passe")
    assert expand("hash password") == "hash password"


def test_fichiers_de_test():
    assert _is_test("backend/tests/api/test_login.py") and _is_test("src/Owner.test.ts")
    assert _is_test("src/test/java/OwnerControllerTests.java") and not _is_test("app/core/security.py")


def test_recherche_en_francais(tmp_path: Path):
    src = tmp_path / "app"
    src.mkdir()
    (src / "securite.py").write_text(
        "def get_password_hash(password: str) -> str:\n    return hasher.hash(password)\n\n"
        "def create_access_token(subject: str) -> str:\n    return jwt.encode({'sub': subject})\n")
    (src / "comptes.py").write_text(
        "def delete_user_me(user):\n    session.delete(user)\n\n"
        "def send_email(to: str, subject: str):\n    smtp.send(to, subject)\n\n"
        "def list_items(limit: int):\n    return session.query(Item).limit(limit)\n")
    (tmp_path / "twincode.toml").write_text(
        '[settings.embeddings]\nbackend = "lsa"\n[settings.structure]\nengine = "builtin"\n'
        f'[[project]]\nname = "app"\npath = "{src}"\n')
    build(tmp_path, log=lambda *a: None)
    ix = Index(tmp_path)
    top = lambda q: ix.symbols[ix.search(q, 1)[0][0]]["name"]
    assert top("hasher un mot de passe") == "get_password_hash"
    assert top("supprimer son compte") == "delete_user_me"
    assert top("créer un jeton d'accès") == "create_access_token"


def test_cache_des_embeddings(tmp_path: Path):
    import numpy as np
    from twincode.embed import Embedder
    from twincode.index import encode_cached

    class Compteur(Embedder):
        name = "faux"
        vus = 0

        def encode(self, texts):
            Compteur.vus += len(texts)
            return np.array([[len(t), 1.0] for t in texts], dtype=np.float32)

    e = Compteur()
    a = encode_cached(tmp_path, e, ["un", "deux"], log=lambda *x: None)
    b = encode_cached(tmp_path, e, ["deux", "trois"], log=lambda *x: None)
    assert Compteur.vus == 3          # « deux » repris du cache
    assert np.allclose(a[1], b[0]) and b.shape == (2, 2)
