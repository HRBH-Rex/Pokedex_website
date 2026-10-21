from flask import Flask, render_template, request, jsonify, session, abort
import requests
import Utils

app = Flask(__name__)
app.secret_key = 'supersecretkey'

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
    if 'team' not in session:
        session['team'] = []
    return render_template("Home_page.html", team=session['team'])


@app.route("/Pokedex")
def Pokedex():
    shown = POKEDEX
    return render_template("Pokedex.html", POKEDEX=shown)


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