from flask import Flask, render_template, request, abort
import requests
import Utils

app = Flask(__name__)

team = []

@app.context_processor
def utility_processor():
    return dict(
        GetPokedexJson = Utils.GetPokedexJson,
        GetPokeData=Utils.GetPokeData,
        GetPokeTyping=Utils.GetPokeTyping,
        GetPokeSprite=Utils.GetPokeSprite,
        GetPokeEvoLine=Utils.GetPokeEvoLine,
    )

POKEDEX = Utils.GetPokedexJson()

@app.route('/')
def Home_page():
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    shown = POKEDEX
    return render_template("Pokedex.html", POKEDEX=shown, team=team)


@app.route("/Pokedex/<pokemon>")
def Pokemon(pokemon):
    pokemon = Utils.GetPokeData(pokemon)
    if not pokemon:
        abort(404)
    return render_template("pokemon.html", pokemon=pokemon, team=team)


@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)