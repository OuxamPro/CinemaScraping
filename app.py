from flask import Flask, render_template
import json

app = Flask(__name__)

def charger_films():

    with open("data_films.json", "r", encoding="utf-8") as f:
        films = json.load(f)

    return films


@app.route("/")
def index():

    films = charger_films()

    return render_template("index.html", films=films)


@app.route("/film/<int:id>")
def film_detail(id):

    films = charger_films()

    film = films[id]

    return render_template("film.html", film=film)


if __name__ == "__main__":
    app.run(debug=True)