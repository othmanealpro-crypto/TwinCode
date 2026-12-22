from nexus import config


def test_ancien_nexus_toml_toujours_lu(tmp_path):
    (tmp_path / "nexus.toml").write_text('[[project]]\nname = "ancien"\npath = "/tmp/x"\n')
    assert config.config_file(tmp_path).name == "nexus.toml"
    assert [p.name for p in config.load(tmp_path)[1]] == ["ancien"]


def test_ancien_nox_toml_toujours_lu(tmp_path):
    (tmp_path / "nox.toml").write_text('[[project]]\nname = "nox"\npath = "/tmp/x"\n')
    assert config.config_file(tmp_path).name == "nox.toml"


def test_twincode_toml_prioritaire(tmp_path):
    (tmp_path / "nexus.toml").write_text('[[project]]\nname = "ancien"\npath = "/tmp/x"\n')
    (tmp_path / "twincode.toml").write_text('[[project]]\nname = "nouveau"\npath = "/tmp/y"\n')
    assert config.config_file(tmp_path).name == "twincode.toml"
    assert [p.name for p in config.load(tmp_path)[1]] == ["nouveau"]


def test_hub_neuf_ecrit_twincode_toml(tmp_path):
    assert config.config_file(tmp_path).name == "twincode.toml"
