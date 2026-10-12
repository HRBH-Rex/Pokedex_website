from flask import Flask, render_template, request, abort
import requests
import Utils

POKEDEX = Utils.GetPokedexJson()

app = Flask(__name__)

@app.context_processor
def utility_processor():
    return dict(
        GetPokeData=Utils.GetPokeData,
        GetPokeTyping=Utils.GetPokeTyping
    )

@app.route('/')
def Home_page():
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    types = request.args.get("type")
    if types:
        shown = [typ["type"]["name"] for typ in POKEDEX["types"] == type]
    else:
        shown = POKEDEX
    return render_template("Pokedex.html", POKEDEX=shown, type=type)


@app.route("/Pokedex/<int:project_id>")
def Pokemon(Species):
    mon = next((typ["type"]["name"] for typ in POKEDEX["types"] == Species), None)
    if not mon:
        abort(404)
    return render_template("pokemon.html", pokemon=mon)


@app.route("/Movedex")
def Movedex():
    return render_template("Movedex.html")


@app.route("/Move")
def Move():
    return render_template("Move.html")


if __name__ == '__main__':
    app.run(port=5000)