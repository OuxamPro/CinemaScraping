import json
import logging
from flask import Flask, render_template, abort

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_FILE = "data_films.json"


def charger_films() -> list[dict]:
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("Fichier %s introuvable.", DATA_FILE)
        return []
    except json.JSONDecodeError as e:
        logger.error("JSON invalide dans %s : %s", DATA_FILE, e)
        return []


@app.route("/")
def index():
    films = charger_films()
    return render_template("index.html", films=films)


@app.route("/film/<int:film_id>")
def film_detail(film_id: int):
    films = charger_films()
    if film_id < 0 or film_id >= len(films):
        abort(404)
    return render_template("film.html", film=films[film_id])


@app.errorhandler(404)
def page_non_trouvee(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def erreur_serveur(e):
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=True)
