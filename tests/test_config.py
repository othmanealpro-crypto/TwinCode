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
