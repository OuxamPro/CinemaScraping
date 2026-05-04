import json
import pytest
from app import app


FILMS_EXEMPLE = [
    {
        "titre": "Film A",
        "date_sortie": "2024-01-01",
        "synopsis": "Un film.",
        "affiche": "http://example.com/a.jpg",
        "genres": ["Action"],
        "duree": 100,
        "seances": ["14:00"],
        "date_seances": "Aujourd'hui",
    },
    {
        "titre": "Film B",
        "date_sortie": "2024-02-01",
        "synopsis": "Un autre film.",
        "affiche": "http://example.com/b.jpg",
        "genres": ["Comédie"],
        "duree": 90,
        "seances": ["16:30"],
        "date_seances": "Aujourd'hui",
    },
]


@pytest.fixture
def client(tmp_path, monkeypatch):
    data_file = tmp_path / "data_films.json"
    data_file.write_text(json.dumps(FILMS_EXEMPLE), encoding="utf-8")
    monkeypatch.setattr("app.DATA_FILE", str(data_file))
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_index_ok(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Film A".encode() in r.data
    assert "Film B".encode() in r.data


def test_film_detail_ok(client):
    r = client.get("/film/0")
    assert r.status_code == 200
    assert "Film A".encode() in r.data


def test_film_detail_second(client):
    r = client.get("/film/1")
    assert r.status_code == 200
    assert "Film B".encode() in r.data


def test_film_detail_hors_bornes(client):
    r = client.get("/film/99")
    assert r.status_code == 404


def test_film_detail_id_negatif(client):
    r = client.get("/film/-1")
    # Flask ne route pas les négatifs sur <int:>, retourne 404
    assert r.status_code == 404


def test_index_fichier_absent(tmp_path, monkeypatch):
    monkeypatch.setattr("app.DATA_FILE", str(tmp_path / "absent.json"))
    app.config["TESTING"] = True
    with app.test_client() as client:
        r = client.get("/")
        assert r.status_code == 200
        assert "Aucun film".encode() in r.data
