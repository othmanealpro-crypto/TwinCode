"""Petit lexique français -> anglais du code, pour chercher en français dans du code en anglais.

La requête garde ses mots et reçoit en plus leur traduction : « supprimer son compte » devient
« supprimer son compte delete remove account ». Ça aide tous les moteurs, surtout LSA.
"""
from __future__ import annotations

import re
import unicodedata

# Expressions d'abord (plusieurs mots), puis mots seuls. Clés sans accents, en minuscules.
PHRASES = {
    "mot de passe": "password", "mots de passe": "password", "nom de famille": "last name",
    "nom d utilisateur": "username", "adresse email": "email", "adresse mail": "email",
    "page d accueil": "home welcome", "base de donnees": "database db", "jeton d acces": "access token",
    "se connecter": "login sign in", "se deconnecter": "logout sign out", "s inscrire": "register signup",
    "s abonner": "follow subscribe", "mettre en favori": "favorite", "mise a jour": "update",
    "mettre a jour": "update", "en favori": "favorite", "pas deja pris": "unique exists",
    "deja utilise": "unique exists", "a jour": "update",
}
MOTS = {
    "ajouter": "add create", "ajoute": "add", "creer": "create new", "cree": "create",
    "supprimer": "delete remove", "effacer": "delete clear", "retirer": "remove",
    "modifier": "update edit", "changer": "change update", "editer": "edit",
    "lire": "read get", "recuperer": "get fetch", "obtenir": "get", "trouver": "find",
    "chercher": "find search", "rechercher": "search find", "filtrer": "filter",
    "trier": "sort", "lister": "list", "liste": "list", "afficher": "show display render",
    "envoyer": "send", "recevoir": "receive", "verifier": "verify check validate",
    "valider": "validate", "controler": "check", "calculer": "compute calculate",
    "convertir": "convert", "formater": "format", "analyser": "parse", "telecharger": "download upload",
    "importer": "import", "exporter": "export", "enregistrer": "save store", "sauvegarder": "save backup",
    "charger": "load", "copier": "copy", "coller": "paste", "generer": "generate",
    "hasher": "hash", "hacher": "hash", "chiffrer": "encrypt", "dechiffrer": "decrypt",
    "reinitialiser": "reset", "renouveler": "refresh renew", "connecter": "connect login",
    "connexion": "login connection", "deconnecter": "logout", "deconnexion": "logout",
    "inscription": "register signup", "authentifier": "authenticate", "authentification": "auth authenticate",
    "suivre": "follow", "abonner": "follow subscribe", "abonnement": "subscription follow",
    "aimer": "like favorite", "favori": "favorite", "favoris": "favorites",
    "paginer": "paginate", "pagination": "pagination", "notifier": "notify",
    "utilisateur": "user", "utilisateurs": "users", "compte": "account", "profil": "profile",
    "jeton": "token", "cle": "key", "courriel": "email", "mail": "email", "fichier": "file",
    "dossier": "folder directory", "image": "image", "photo": "photo image", "commentaire": "comment",
    "commentaires": "comments", "article": "article post", "articles": "articles posts",
    "message": "message", "commande": "order command", "panier": "cart", "paiement": "payment",
    "facture": "invoice", "produit": "product", "prix": "price", "client": "customer client",
    "proprietaire": "owner", "proprietaires": "owners", "animal": "pet animal", "animaux": "pets",
    "veterinaire": "vet", "veterinaires": "vets", "visite": "visit", "visites": "visits",
    "rendez": "appointment", "date": "date", "naissance": "birth", "nom": "name", "titre": "title",
    "erreur": "error", "erreurs": "errors", "exception": "exception", "journal": "log",
    "reglages": "settings", "parametres": "settings params", "configuration": "config settings",
    "requete": "request query", "reponse": "response", "serveur": "server", "route": "route",
    "tableau": "table array", "bord": "dashboard", "formulaire": "form", "bouton": "button",
    "menu": "menu", "fenetre": "window modal", "theme": "theme", "sombre": "dark",
    "presse": "clipboard", "texte": "text", "recherche": "search", "tache": "task", "taches": "tasks",
    "propre": "own me", "mon": "me", "autre": "other", "tous": "all", "toutes": "all",
    "nouveau": "new", "nouvelle": "new", "actuel": "current", "courant": "current",
    "sante": "health", "etat": "status state", "date limite": "deadline", "ville": "city",
    "adresse": "address", "telephone": "phone telephone", "email": "email",
}


def _plain(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def expand(query: str) -> str:
    """Ajoute à la requête la traduction anglaise de ses mots français connus."""
    plain = f" {_plain(query)} "
    extra = []
    for fr, en in PHRASES.items():
        if f" {fr} " in plain:
            extra.append(en)
            plain = plain.replace(f" {fr} ", " ")
    extra += [MOTS[w] for w in plain.split() if w in MOTS]
    return query if not extra else query + " " + " ".join(extra)
