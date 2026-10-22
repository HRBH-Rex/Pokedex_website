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
    else:
        shown = POKEDEX
        return render_template("Pokedex.html", shown=shown)

app.route("toggle_team")
def Add_to_team(pokemon):
    if pokemon in session["team"]:
        session["team"].remove(pokemon)
    else:
        session["team"].append(pokemon)


@app.route("/Pokedex/<pokemon>", methods=["GET", "POST"])
def Pokemon(pokemon):
    # If the URL parameter is a name, GetPokeData fetches the full dictionary
    poke_data = Utils.GetPokeData(pokemon)
    if not poke_data:
        abort(404)

    if request.method == "POST":
        if 'team' not in session:
            session['team'] = []

        # Check by a unique identifier (like name or ID) because dictionary objects 
        # stored in sessions can sometimes be treated as distinct instances.
        # Assuming poke_data has a 'name' key:
        found = False
        for index, item in enumerate(session["team"]):
            if item.get("name") == poke_data.get("name"):
                session["team"].pop(index)
                found = True
                break
        
        if not found:
            session["team"].append(poke_data)

        # CRITICAL: Tell Flask the session content has mutated
        session.modified = True
        print("Current Team:", session["team"])

        # Return JSON since your frontend is using fetch()
        return jsonify({
            "success": True, 
            "team_count": len(session["team"]),
            "in_team": not found
        })
    
    # Standard GET request just renders the page normally
    return render_template("pokemon.html", pokemon=poke_data)


@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)


@app.route('/add_to_team', methods=['POST'])
def add_to_team():
    # Get the dictionary sent from JavaScript
    item = request.get_json()
    
    if 'team' not in session:
        session['team'] = []
    
    # Append the dictionary to the session list
    # Reassigning session['team'] ensures Flask detects the mutable change
    team = session['team']
    team.append(item)
    session['team'] = team 
    
    return jsonify({"success": True, "team_count": len(session['team'])})