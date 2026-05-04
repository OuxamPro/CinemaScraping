# ─────────────────────────────────────────────────────────────
#  scraper.py  –  Extracteur de données cinéma
#
#  Fonctionnement :
#   1. Lit le fichier HTML local du site Pathé (pathe.html)
#   2. Localise le bloc JSON embarqué dans la balise <script id="ng-state">
#   3. Extrait les informations de chaque film
#   4. Sauvegarde le résultat dans data_films.json
# ─────────────────────────────────────────────────────────────

import json
import logging
import sys
from bs4 import BeautifulSoup

# Configuration du logger : affiche les messages avec leur niveau (INFO, ERROR…)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Fichier de sortie lu ensuite par Flask
DATA_FILE = "data_films.json"

# Image de remplacement si l'affiche est absente
PLACEHOLDER_IMAGE = "https://via.placeholder.com/300x450?text=No+Image"


def _extraire_film(f: dict) -> dict:
    """Transforme un objet film brut (issu du JSON Pathé) en dictionnaire propre.
    Toutes les clés ont une valeur par défaut pour éviter les KeyError.
    """
    # posterPath peut être None ou absent — on force un dict vide pour .get()
    poster_info = f.get("posterPath") or {}

    return {
        "titre":        f.get("title", "Titre inconnu"),
        # releaseAt est une liste de dates — on prend la première
        "date_sortie":  (f.get("releaseAt") or ["Inconnue"])[0],
        # hubbleCasting contient le casting / résumé court sur le site Pathé
        "synopsis":     f.get("hubbleCasting", "Résumé non disponible"),
        # "md" = taille medium de l'affiche
        "affiche":      poster_info.get("md", PLACEHOLDER_IMAGE),
        "genres":       f.get("genres", []),
        "duree":        f.get("duration", 0),
        # Séances fictives — à remplacer par un vrai scraping des horaires
        "seances":      ["14:00", "16:30", "20:00"],
        "date_seances": "Aujourd'hui",
    }


def _trouver_liste_films(data: dict) -> list[dict]:
    """Parcourt la structure JSON (complexe et variable) de Pathé
    pour trouver la clé 'shows' qui contient la liste des films.
    Retourne une liste vide si introuvable.
    """
    for key, valeur in data.items():
        # La structure est : { clé: { "b": { "shows": [...] } } }
        node_b = valeur.get("b", {}) if isinstance(valeur, dict) else {}
        if isinstance(node_b, dict) and "shows" in node_b:
            return node_b["shows"]
    return []


def extraire_donnees_cinema(fichier_html: str) -> list[dict]:
    """Fonction principale du scraper.
    Lit le fichier HTML, extrait les films et retourne la liste.
    """
    # ── Étape 1 : lecture du fichier HTML ──
    try:
        with open(fichier_html, "r", encoding="utf-8") as f:
            contenu = f.read()
    except FileNotFoundError:
        logger.error("Fichier HTML introuvable : %s", fichier_html)
        return []

    # ── Étape 2 : parsing HTML avec BeautifulSoup ──
    soup = BeautifulSoup(contenu, "html.parser")

    # Le site Pathé stocke ses données dans un <script id="ng-state"> (Angular)
    script_tag = soup.find("script", id="ng-state")
    if not script_tag:
        logger.error("Balise <script id='ng-state'> introuvable dans %s", fichier_html)
        return []

    # ── Étape 3 : décodage du JSON embarqué ──
    try:
        data_brute = json.loads(script_tag.string)
    except (json.JSONDecodeError, TypeError) as e:
        logger.error("JSON invalide dans la balise ng-state : %s", e)
        return []

    # ── Étape 4 : navigation dans la structure pour trouver les films ──
    liste_brute = _trouver_liste_films(data_brute)
    if not liste_brute:
        logger.warning("Aucune liste de films trouvée dans les données.")
        return []

    # ── Étape 5 : transformation de chaque film en dict propre ──
    films = [_extraire_film(f) for f in liste_brute]
    logger.info("%d film(s) extrait(s).", len(films))
    return films


def sauvegarder_films(films: list[dict], fichier_sortie: str = DATA_FILE) -> None:
    """Écrit la liste des films dans un fichier JSON lisible (indent=4)."""
    with open(fichier_sortie, "w", encoding="utf-8") as out:
        json.dump(films, out, ensure_ascii=False, indent=4)
    logger.info("Données sauvegardées dans %s", fichier_sortie)


# ── Point d'entrée ────────────────────────────────────────────

if __name__ == "__main__":
    films = extraire_donnees_cinema("pathe.html")
    if not films:
        logger.error("Aucun film extrait — arrêt.")
        sys.exit(1)
    sauvegarder_films(films)
