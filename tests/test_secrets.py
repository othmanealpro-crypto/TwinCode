from pathlib import Path

from twincode.extract import extract_project, ignored, mask_secrets

CLE = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYW5vbiIsInJlZiI6Inh5eiJ9.c2lnbmF0dXJlLWZhdXNzZS0xMjM0NTY"


def test_masque_les_cles_connues():
    src = f'''key = "sk-proj-abcdefghijklmnop1234"
supabase = '{CLE}'
aws = "AKIAABCDEFGHIJKLMNOP"
gh = "ghp_abcdefghijklmnopqrstuvwxyz0123456789"
'''
    out = mask_secrets(src)
    for s in ("sk-proj-abcdef", CLE, "AKIAABCD", "ghp_abcdef"):
        assert s not in out
    assert out.count("\n") == src.count("\n")


def test_masque_mots_de_passe_et_urls():
    out = mask_secrets('DB = "postgres://user:Sup3rS3cret@db:5432/app"\npassword: "hunter2xyz",\n')
    assert "Sup3rS3cret" not in out and "hunter2xyz" not in out
    assert "postgres://user:" in out


def test_laisse_le_code_normal():
    src = 'def check_password(password: str) -> bool:\n    token = get_token()\n    title = "Bonjour le monde"\n'
    assert mask_secrets(src) == src


def test_index_sans_secret(tmp_path: Path):
    (tmp_path / "app.py").write_text(f'def client():\n    """Client Supabase."""\n    return connect("{CLE}")\n')
    syms = extract_project("p", tmp_path)
    assert syms and CLE not in syms[0].code
    assert CLE in extract_project("p", tmp_path, mask=False)[0].code


def test_twincodeignore(tmp_path: Path):
    (tmp_path / "client").mkdir()
    (tmp_path / "client" / "contrat.py").write_text("def secret_client():\n    return 1\n")
    (tmp_path / "ok.py").write_text("def visible():\n    return 1\n")
    (tmp_path / ".twincodeignore").write_text("# confidentiel\nclient/\n")
    assert [s.name for s in extract_project("p", tmp_path)] == ["visible"]
    assert ignored("a/b/gen.py", ["gen.py"]) and ignored("x/y.py", ["x"]) and not ignored("xy.py", ["x"])
