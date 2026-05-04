# ─────────────────────────────────────────────────────────────
#  app.py  –  Serveur web Flask
#  Lance l'application et définit les routes (URLs disponibles)
# ─────────────────────────────────────────────────────────────

import json
import logging
from flask import Flask, render_template, abort

# Création de l'application Flask
app = Flask(__name__)

# Configuration du logger : affiche les messages INFO/ERROR dans le terminal
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Chemin vers le fichier JSON généré par le scraper
DATA_FILE = "data_films.json"


def charger_films() -> list[dict]:
    """Lit et retourne la liste des films depuis le fichier JSON.
    Retourne une liste vide si le fichier est absent ou corrompu.
    """
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        # Le scraper n'a pas encore été lancé
        logger.error("Fichier %s introuvable.", DATA_FILE)
        return []
    except json.JSONDecodeError as e:
        # Le fichier existe mais son contenu est invalide
        logger.error("JSON invalide dans %s : %s", DATA_FILE, e)
        return []


# ── Routes ────────────────────────────────────────────────────

@app.route("/")
def index():
    """Page d'accueil : affiche la liste de tous les films."""
    films = charger_films()
    return render_template("index.html", films=films)


@app.route("/film/<int:film_id>")
def film_detail(film_id: int):
    """Page détail d'un film, identifié par sa position dans la liste.
    Retourne une erreur 404 si l'identifiant est hors-bornes.
    """
    films = charger_films()

    # Vérifie que l'ID demandé correspond à un film existant
    if film_id < 0 or film_id >= len(films):
        abort(404)

    return render_template("film.html", film=films[film_id])


# ── Gestionnaires d'erreurs ───────────────────────────────────

@app.errorhandler(404)
def page_non_trouvee(e):
    """Affiche une page 404 personnalisée au lieu du message d'erreur Flask par défaut."""
    return render_template("404.html"), 404


@app.errorhandler(500)
def erreur_serveur(e):
    """Affiche une page 500 personnalisée en cas d'erreur interne."""
    return render_template("500.html"), 500


# ── Point d'entrée ────────────────────────────────────────────

if __name__ == "__main__":
    # debug=True : rechargement automatique à chaque modification du code
    app.run(debug=True)
