from flask import Flask, render_template, request, session, jsonify, abort
import requests
import Utils

app = Flask(__name__)
app.secret_key = 'supersecretkey'

@app.context_processor
def utility_processor():
    return dict(
        GetPokedexJson = Utils.GetPokedexJson,
        GetExpandedPokedex=Utils.GetExpandedPokedex,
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
    search_query = request.args.get("q", "").strip()
    if search_query:
        shown = [p for p in POKEDEX if search_query.lower() in p["name"].lower()]
        shown = Utils.GetExpandedPokedex(shown)
    else:
        shown = Utils.GetExpandedPokedex(POKEDEX),

    types = request.args.getlist("type")
    if types:
        for pokemon in shown:
            typing = Utils.GetPokeTyping(pokemon)
            for type in types:
                shown = [p for p in shown if type in typing]
        return render_template("Pokedex.html", shown=shown)
    else:
        return render_template("Pokedex.html", shown=shown)

app.route("toggle_team")
def Add_to_team(pokemon):
    if pokemon in session["team"]:
        session["team"].remove(pokemon)
    else:
        session["team"].append(pokemon)


@app.route("/Pokedex/<pokemon>", methods=['GET'])
def Pokemon(pokemon):
    pokemon = Utils.GetPokeData(pokemon)
    if not pokemon:
        abort(404)
    return render_template("pokemon.html", pokemon=pokemon)

@app.route("/update-team", methods=['POST'])
def update_team():
    data = request.get_json()
    updated_team = data.get('team', [])
    session['team'] = updated_team
    return jsonify({'message': 'Team updated successfully'})


@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)