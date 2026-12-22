from pathlib import Path

from twincode.architecture import analyse, to_markdown

FIX = Path(__file__).parent / "fixtures" / "archi"


def edges(a, kind):
    return {(e["from"], e["to"]) for e in a["edges"] if e["kind"] == kind}


def test_expo_supabase():
    a = analyse("carnet", FIX / "carnet-expo")
    assert {"Expo", "React Native"} <= set(a["stack"]["front"]) and "Supabase" in a["stack"]["db"]
    t = {x["name"]: x for x in a["tables"]}
    assert t["notes"]["fks"] == ["carnets"] and "texte" in t["notes"]["columns"]
    assert ("J:hooks/useNotes.ts", "T:notes") in edges(a, "writes")
    assert ("J:app/reglages.tsx", "T:carnets") in edges(a, "writes")
    assert ("J:app/(tabs)/index.tsx", "J:components/NoteCarte.tsx") in edges(a, "uses")  # alias @/
    assert {n["id"]: n["type"] for n in a["nodes"]}["J:app/reglages.tsx"] == "écran"


def test_express_prisma_and_secrets():
    root = FIX / "atelier-express"
    a = analyse("atelier", root)
    assert {r["path"] for r in a["routes"]} >= {"/reservations", "/reservations/:id/confirmer"}
    assert ("H:web/index.html", "J:src/routes/reservations.js") in edges(a, "http")
    assert ("T:reservation", "T:client") in edges(a, "fk")
    md = to_markdown(a)
    assert "ne-pas-lire" not in md and "DATABASE_URL" not in md  # .env jamais lu


def test_django():
    a = analyse("biblio", FIX / "bibliotheque")
    assert ("P:livres/views.py", "T:livres_livre") in edges(a, "reads")
    assert ("T:livres_livre", "T:livres_auteur") in edges(a, "fk")
    assert len(a["routes"]) == 2


def test_supabase_rpc_and_functions():
    a = analyse("carnet", FIX / "carnet-expo")
    assert ("J:lib/notesService.ts", "F:archiver_note") in edges(a, "rpc")
    assert ("F:archiver_note", "T:notes") in edges(a, "writes")
    assert ("J:lib/notesService.ts", "J:supabase/functions/rappel/index.ts") in edges(a, "http")
    fks = {t["name"]: t["fks"] for t in a["tables"]}
    assert fks["notes"] == ["carnets"]  # pas de fausse relation venue d'un ALTER voisin


def test_concat_url_django_include_and_dart_base_url():
    a = analyse("atelier", FIX / "atelier-express")
    assert any(c["raw"].startswith("/api/reservations/{x}/confirmer") and c["route"] for c in a["calls"])
    d = analyse("biblio", FIX / "bibliotheque")
    assert {r["path"] for r in d["routes"]} == {"/api/livres/", "/api/livres/<int:pk>/"}
    assert ("D:lecteur/lib/catalogue_client.dart", "P:livres/urls.py") in edges(d, "http")


def test_python_http_server():
    a = analyse("meteo", FIX / "station-meteo")
    assert a["kind"] == "full-stack"
    assert all(c["route"] for c in a["calls"])


def test_spring_service_package_feign_and_owner_side():
    a = analyse("logistique", FIX / "logistique")
    types = {n["label"]: n["type"] for n in a["nodes"]}
    assert types["Colis"] == "entité" and types["ColisRepository"] == "repository"
    assert "Spring Boot" in a["stack"]["back"]
    assert ("C:livraison/SuiviColis", "C:entrepot/ColisApi") in edges(a, "http")
    fks = {t["name"]: t["fks"] for t in a["tables"]}
    assert fks["colis"] == [] and fks["etapes"] == ["colis"]


def test_wrappers_query_strings_and_generated_docs():
    a = analyse("atelier", FIX / "atelier-express")
    plan = [c for c in a["calls"] if c["file"] == "web/planning.js"]
    assert len(plan) == 3 and all(c["route"] for c in plan)  # lireJson(...) et '/api/reservations' + filtre
    e = analyse("carnet", FIX / "carnet-expo")
    assert ("J:lib/archives.tsx", "F:archiver_note") in edges(e, "rpc")  # appelerFonction('archiver_note') via supabase.rpc(nom)
    assert not any(n["label"] in ("nom", "fantome") for n in e["nodes"])  # nom dans un commentaire ignoré
    b = analyse("logistique", FIX / "logistique")
    assert b["kind"] == "backend" and not any(n["file"].startswith("reference/") for n in b["nodes"])
    assert "adresse" not in {t["name"] for t in b["tables"]}  # @Embeddable n'est pas une table


def test_python_sql_in_triple_quotes_and_fstrings():
    a = analyse("recettes", FIX / "recettes")
    assert {r["path"] for r in a["routes"]} == {"/", "/ajout"}
    t = {x["name"] for x in a["tables"]}
    assert {"cuisine_recette", "cuisine_ingredient"} <= t
    assert ("P:app.py", "T:cuisine_ingredient") in edges(a, "writes")
