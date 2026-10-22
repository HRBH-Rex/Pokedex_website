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
        GetPokeEvoLine=Utils.GetPokeEvoLine,
    )

POKEDEX = Utils.GetPokedexJson()

@app.route('/')
def Home_page():
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    shown = POKEDEX
    return render_template("Pokedex.html", POKEDEX=shown)


@app.route("/Pokedex")
def Pokedex():
    search_query = request.args.get("q", "").strip()
    if search_query:
        shown = [p for p in POKEDEX if search_query.lower() in p["name"].lower()]
        #shown = Utils.GetExpandedPokedex(shown)
    else:
        shown = POKEDEX
        #shown = Utils.GetExpandedPokedex(POKEDEX),
    
    #types = request.args.getlist("type")
    #if types:
    #   for pokemon in shown:
    #        typing = Utils.GetPokeTyping(pokemon)
    #        for type in types:
    #           shown = [p for p in shown if type in typing]
    #   return render_template("Pokedex.html", shown=shown)
    #else:
    #   return render_template("Pokedex.html", shown=shown)

        return render_template("Pokedex.html", shown=shown)


@app.route("/Movedex")
def Movedex():
    return render_template("Movedex.html")


@app.route("/Move")
def Move():
    return render_template("Move.html")


if __name__ == '__main__':
    app.run(port=5000)