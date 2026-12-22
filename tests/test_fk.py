from twincode.architecture import analyse


def test_implicit_foreign_key_from_column_name(tmp_path):
    (tmp_path / "schema.sql").write_text(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);\n"
        "CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER, owner_id INTEGER, title TEXT);\n"
    )
    a = analyse("demo", tmp_path)
    posts = next(t for t in a["tables"] if t["name"] == "posts")
    # user_id -> users (même nom à un s près) ; owner_id ne correspond à aucune table : rien n'est inventé
    assert posts["fks"] == ["users"]
