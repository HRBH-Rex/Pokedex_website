from flask import Flask, render_template, request, abort
import requests
import Utils

app = Flask(__name__)


@app.context_processor
def utility_processor():
    return dict(
        GetPokedexJson = Utils.GetPokedexJson,
        GetPokeData=Utils.GetPokeData,
        GetPokeTyping=Utils.GetPokeTyping,
        GetPokeSprite=Utils.GetPokeSprite,
        #GetPokeEvoLine=Utils.GetPokeEvoLine,
    )

POKEDEX = Utils.GetPokedexJson()

@app.route('/')
def Home_page():
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    shown = POKEDEX
    return render_template("Pokedex.html", POKEDEX=shown)


@app.route("/Pokedex/<mon>")
def Pokemon(mon):
    mon = Utils.GetPokeData(POKEDEX, mon)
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