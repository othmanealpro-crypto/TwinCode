from twincode.explore import detect_stack


def test_ignore_les_manifestes_des_dependances(tmp_path):
    (tmp_path / "app.py").write_text("print(1)\n")
    venv = tmp_path / ".venv" / "lib"
    venv.mkdir(parents=True)
    (venv / "pyproject.toml").write_text('[tool.ruff]\nselect = ["PLR0911"]\n')
    (tmp_path / "node_modules" / "x").mkdir(parents=True)
    (tmp_path / "node_modules" / "x" / "package.json").write_text('{"dependencies": {"react": "1"}}')
    r = detect_stack(tmp_path)
    assert r["languages"] == ["Python"]  # déduit des fichiers, pas du .venv
    assert r["deps"] == [] and r["keywords"] == []


def test_manifeste_du_projet(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi>=0.1\n# commentaire\n")
    r = detect_stack(tmp_path)
    assert r["languages"] == ["Python"] and "fastapi" in r["keywords"]
