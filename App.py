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


@app.route("/Pokedex/<pokemon>", methods=["GET", "POST"])
def Pokemon(pokemon):
    #recieves pokemon name as string
    print("ROUTE RECEIVED POKEMON:", pokemon)
    #gets pokemon dict using name
    pokemon = Utils.GetPokeData(pokemon)

    #if method post is used (add to/remove from party function)
    if request.method == "POST":
        #creates team membership dict
        poke_data = {"name": pokemon["name"], "typing":Utils.GetPokeTyping(pokemon), "sprite":Utils.GetPokeSprite(pokemon, "default")}

        #checks if pokemon is already in team
        found = False
        for index, member in enumerate(session["team"]):
            if member["name"] == poke_data["name"]:
                print(f"removing {poke_data["name"]} from team")
                session["team"].pop(index)#if so then removes them
                found = True
                break
        #if not then adds them
        if found == False:
            print(f"adding {poke_data["name"]} to team")
            session["team"].append(poke_data)

        # CRITICAL: Tell Flask the session content has mutated
        session.modified = True
        print("Current Team:")
        for member in session["team"]:
            print(member["name"])

        return render_template("pokemon.html", pokemon=pokemon)
    else:
        return render_template("pokemon.html", pokemon=pokemon)





@app.route("/Teams", methods=["GET", "POST"])
def Teams():
    pokemon = request.form.get('pokemon_name')
    
    if request.method == "POST":
        #if method post is used (add to/remove from party function)
        if pokemon:
            #checks if pokemon is already in team
            found = False
            for index, member in enumerate(session["team"]):
                if member["name"] == pokemon:
                    print(f"removing {pokemon} from team")
                    session["team"].pop(index)#if so then removes them
                    found = True
                    break
            #if not then adds them
            if found == False:
                print(f"adding {pokemon} to team")
                session["team"].append(pokemon)

            # CRITICAL: Tell Flask the session content has mutated
            session.modified = True
            print("Current Team:")
            for member in session["team"]:
                print(member["name"])

            return render_template("Teams.html", team=session["team"])
    else:
        return render_template("Teams.html", team=session["team"])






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