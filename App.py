from flask import Flask, render_template, request, session, abort
import requests
import Utils

app = Flask(__name__)
app.secret_key = "secret_key"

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
    session["team"] = []
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    # Get the search query from the URL (e.g., /Pokedex?q=pikachu)
    search_query = request.args.get("q", "").strip()
    
    if search_query:
        # Filter the list of dictionaries where the name matches the query (case-insensitive)
        shown = [p for p in POKEDEX if search_query.lower() in p["name"].lower()]
    else:
        # If no search query, show everything
        shown = POKEDEX # Or shown = POKEDEX
        
    return render_template("Pokedex.html", shown=shown)


@app.route("/Pokedex/<pokemon>")
def Pokemon(pokemon):
    pokemon = Utils.GetPokeData(pokemon)
    if not pokemon:
        abort(404)
    return render_template("pokemon.html", pokemon=pokemon)


@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)