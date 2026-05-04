import json
import logging
import sys
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

DATA_FILE = "data_films.json"
PLACEHOLDER_IMAGE = "https://via.placeholder.com/300x450?text=No+Image"


def _extraire_film(f: dict) -> dict:
    poster_info = f.get("posterPath") or {}
    return {
        "titre": f.get("title", "Titre inconnu"),
        "date_sortie": (f.get("releaseAt") or ["Inconnue"])[0],
        "synopsis": f.get("hubbleCasting", "Résumé non disponible"),
        "affiche": poster_info.get("md", PLACEHOLDER_IMAGE),
        "genres": f.get("genres", []),
        "duree": f.get("duration", 0),
        "seances": ["14:00", "16:30", "20:00"],
        "date_seances": "Aujourd'hui",
    }


def _trouver_liste_films(data: dict) -> list[dict]:
    for key, valeur in data.items():
        node_b = valeur.get("b", {}) if isinstance(valeur, dict) else {}
        if isinstance(node_b, dict) and "shows" in node_b:
            return node_b["shows"]
    return []


def extraire_donnees_cinema(fichier_html: str) -> list[dict]:
    try:
        with open(fichier_html, "r", encoding="utf-8") as f:
            contenu = f.read()
    except FileNotFoundError:
        logger.error("Fichier HTML introuvable : %s", fichier_html)
        return []

    soup = BeautifulSoup(contenu, "html.parser")
    script_tag = soup.find("script", id="ng-state")

    if not script_tag:
        logger.error("Balise <script id='ng-state'> introuvable dans %s", fichier_html)
        return []

    try:
        data_brute = json.loads(script_tag.string)
    except (json.JSONDecodeError, TypeError) as e:
        logger.error("JSON invalide dans la balise ng-state : %s", e)
        return []

    liste_brute = _trouver_liste_films(data_brute)
    if not liste_brute:
        logger.warning("Aucune liste de films trouvée dans les données.")
        return []

    films = [_extraire_film(f) for f in liste_brute]
    logger.info("%d film(s) extrait(s).", len(films))
    return films


def sauvegarder_films(films: list[dict], fichier_sortie: str = DATA_FILE) -> None:
    with open(fichier_sortie, "w", encoding="utf-8") as out:
        json.dump(films, out, ensure_ascii=False, indent=4)
    logger.info("Données sauvegardées dans %s", fichier_sortie)


if __name__ == "__main__":
    films = extraire_donnees_cinema("pathe.html")
    if not films:
        logger.error("Aucun film extrait — arrêt.")
        sys.exit(1)
    sauvegarder_films(films)
