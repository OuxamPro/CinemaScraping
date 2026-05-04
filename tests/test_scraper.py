import json
import pytest
from scraper import _extraire_film, _trouver_liste_films, extraire_donnees_cinema


# --- _extraire_film ---

def test_extraire_film_complet():
    f = {
        "title": "Mon Film",
        "releaseAt": ["2024-01-15"],
        "hubbleCasting": "Super synopsis",
        "posterPath": {"md": "http://example.com/img.jpg"},
        "genres": ["Action", "Drame"],
        "duration": 120,
    }
    result = _extraire_film(f)
    assert result["titre"] == "Mon Film"
    assert result["date_sortie"] == "2024-01-15"
    assert result["synopsis"] == "Super synopsis"
    assert result["affiche"] == "http://example.com/img.jpg"
    assert result["genres"] == ["Action", "Drame"]
    assert result["duree"] == 120


def test_extraire_film_champs_manquants():
    result = _extraire_film({})
    assert result["titre"] == "Titre inconnu"
    assert result["date_sortie"] == "Inconnue"
    assert result["synopsis"] == "Résumé non disponible"
    assert "placeholder" in result["affiche"]
    assert result["genres"] == []
    assert result["duree"] == 0


def test_extraire_film_poster_none():
    result = _extraire_film({"posterPath": None})
    assert "placeholder" in result["affiche"]


def test_extraire_film_release_at_vide():
    result = _extraire_film({"releaseAt": []})
    assert result["date_sortie"] == "Inconnue"


# --- _trouver_liste_films ---

def test_trouver_liste_films_trouve():
    data = {"key1": {"b": {"shows": [{"title": "Film A"}]}}}
    result = _trouver_liste_films(data)
    assert result == [{"title": "Film A"}]


def test_trouver_liste_films_absent():
    assert _trouver_liste_films({}) == []
    assert _trouver_liste_films({"k": {"b": {}}}) == []


# --- extraire_donnees_cinema ---

def test_extraire_fichier_introuvable():
    result = extraire_donnees_cinema("fichier_inexistant.html")
    assert result == []


def test_extraire_sans_script_ng_state(tmp_path):
    html = tmp_path / "test.html"
    html.write_text("<html><body></body></html>", encoding="utf-8")
    result = extraire_donnees_cinema(str(html))
    assert result == []


def test_extraire_json_invalide(tmp_path):
    html = tmp_path / "test.html"
    html.write_text(
        '<html><body><script id="ng-state">not json</script></body></html>',
        encoding="utf-8",
    )
    result = extraire_donnees_cinema(str(html))
    assert result == []


def test_extraire_films_valides(tmp_path):
    shows = [{"title": "Film X", "duration": 90}]
    data = {"k": {"b": {"shows": shows}}}
    script_content = json.dumps(data)
    html = tmp_path / "test.html"
    html.write_text(
        f'<html><body><script id="ng-state">{script_content}</script></body></html>',
        encoding="utf-8",
    )
    result = extraire_donnees_cinema(str(html))
    assert len(result) == 1
    assert result[0]["titre"] == "Film X"
    assert result[0]["duree"] == 90
