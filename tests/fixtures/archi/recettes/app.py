"""Module : un vrai docstring avec .rpc('fantome') et @app.get("/faux")."""
from fastapi import FastAPI
import sqlite3

app = FastAPI()
cur = sqlite3.connect("x.db").cursor()


def page(titre):
    html = f"""
<h1>{titre}</h1>
"""
    return html


@app.get("/")
def accueil():
    # @app.get("/commentaire")
    cur.execute(
        """
        SELECT * FROM cuisine_recette
        """
    )
    return page("x")


@app.post("/ajout")
def ajout():
    cur.execute(
        """
        INSERT INTO cuisine_ingredient (nom) VALUES (?)
        """
    )
