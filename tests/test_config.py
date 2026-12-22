from twincode import config


def test_twincode_toml_lu(tmp_path):
    (tmp_path / "twincode.toml").write_text('[[project]]\nname = "app"\npath = "/tmp/y"\n')
    assert config.config_file(tmp_path).name == "twincode.toml"
    assert [p.name for p in config.load(tmp_path)[1]] == ["app"]


def test_hub_neuf_ecrit_twincode_toml(tmp_path):
    assert config.config_file(tmp_path).name == "twincode.toml"


def test_twincode_home(tmp_path, monkeypatch):
    monkeypatch.setenv("TWINCODE_HOME", str(tmp_path))
    assert config.home() == tmp_path.resolve()


def test_exclure_puis_remettre(tmp_path):
    (tmp_path / "twincode.toml").write_text(
        '[settings.graph]\nneighbors = 6\n\n[[project]]\nname = "a"\npath = "/tmp/a"\n\n[[project]]\nname = "b"\npath = "/tmp/b"\n')
    assert config.set_excluded(tmp_path, "b", True)
    assert {p.name: p.exclude for p in config.load(tmp_path)[1]} == {"a": False, "b": True}
    assert config.set_excluded(tmp_path, "b", True)  # deux fois : une seule ligne
    assert config.config_file(tmp_path).read_text().count("exclude") == 1
    assert config.set_excluded(tmp_path, "b", False)
    assert not any(p.exclude for p in config.load(tmp_path)[1])
    assert not config.set_excluded(tmp_path, "inconnu", True)
