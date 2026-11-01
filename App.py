from flask import Flask, render_template, redirect, url_for, flash, abort, request, session
from werkzeug.security import check_password_hash, generate_password_hash
import Utils, pymysql, os, json

app = Flask(__name__)
app.secret_key = 'supersecretkey'

def get_db():
	return pymysql.connect(
		host=os.environ.get("DB_HOST", "localhost"),
		user=os.environ.get("DB_USER", "flaskuser"),
		password=os.environ.get("DB_PASSWORD", "flaskpass"),
		database=os.environ.get("DB_NAME", "pokedex_prototype"),
		cursorclass=pymysql.cursors.DictCursor,
	)


@app.context_processor
def utility_processor():
    return dict(
        GetPokedexJson = Utils.GetPokedexJson,
        GetExpandedPokedex = Utils.GetExpandedPokedex,
        GetPokeData=Utils.GetPokeData,
        GetPokeTyping=Utils.GetPokeTyping,
        GetPokeSprite=Utils.GetPokeSprite,
        GetPokeEvoLine=Utils.GetPokeEvoLine,
        CheckGetUserTeam=Utils.CheckGetUserTeam,
    )


@app.route('/')
def Home_page():
    session.clear()
    return render_template("Home_page.html")


@app.route("/Pokedex")
def Pokedex():
    pokedex = Utils.GetPokedexJson()
    search_query = request.args.get("q", "").strip()
    if search_query:
        shown = [p for p in pokedex if search_query.lower() in p["name"].lower()]
    else:
        shown = pokedex
        return render_template("Pokedex.html", shown=shown)


@app.route("/Pokedex/<pokemon>", methods=["GET", "POST"])
def Pokemon(pokemon):
    #recieves pokemon name as string
    print("ROUTE RECEIVED POKEMON:", pokemon)
    #gets pokemon dict using name
    pokemon = Utils.GetPokeData(pokemon)

    #if method post is used (add to/remove from party function)
    if request.method == "POST":
        space = False
        for i in range(len(session["team"])):
            if session["team"][i] == {"name": "", "typing": [], "sprite": ""}:
                space = i
                print(f"space found at {space} place")
                break
        #creates team membership dict
        if len(session["team"]) <= 5:
            poke_data = {"name": pokemon["name"], "typing":Utils.GetPokeTyping(pokemon), "sprite":Utils.GetPokeSprite(pokemon, "default")}

            #checks if pokemon is already in team
            found = False
            for index, member in enumerate(session["team"]):
                if member["name"] == poke_data["name"]:
                    flash(f"removed {poke_data["name"]} from team")
                    session["team"].pop(index)#if so then removes them
                    found = True
                    break
            #if not then adds them
            if found == False:
                session["team"].append(poke_data)
                flash(f"added {poke_data["name"]} to team")
            
            session.modified = True
            print(len(session["team"]))
            return render_template("pokemon.html", pokemon=pokemon)

        if space:
            poke_data = {"name": pokemon["name"], "typing":Utils.GetPokeTyping(pokemon), "sprite":Utils.GetPokeSprite(pokemon, "default")}
            session["team"][space] = poke_data
            flash(f"added {poke_data["name"]} to team")
            return render_template("pokemon.html", pokemon=pokemon)
        
        #caps team at six members
        else:
            flash("your team already has 6 members!")
            return render_template("pokemon.html", pokemon=pokemon)
    else:
        return render_template("pokemon.html", pokemon=pokemon)


@app.route("/Teams", methods=["GET", "POST"])
def Teams():
    #creates team if it doesnt exist
    if "team" not in session:
        session["team"] = []
    
    if request.form.get("party_button") == "Remove":
        ###for removing pokemon from team###
        pokemon = request.form.get('pokemon_name')
        if pokemon:
            #checks if pokemon is already in team
            for index, member in enumerate(session["team"]):
                if member["name"] == pokemon:
                    flash(f"removed {member["name"]} from team")
                    session["team"].pop(index)#if so then removes them
                    break
            session.modified = True
            return render_template("Teams.html", team=session["team"])

        ###for saving team in database###
    elif request.form.get("Save_team_button") == "Save_team":
        connection = get_db()
        result, row = Utils.CheckGetUserTeam(session.get("User_id"))#row is only used when getting the team FROM the database
        raw_team = session.get("team", [])
        team = list(raw_team) + [{"name": "", "typing": [], "sprite": ""}] * (6 - len(raw_team))  # tailors team to include blank spaces up to six
        ### for updating users team
        if result:
            try:
                with connection.cursor() as cursor:
                    for i in range(len(team)):
                        pokemon_data = team[i]
                        pokemon_json = json.dumps(pokemon_data) if pokemon_data is not None else None
                        query = f"UPDATE Teams SET pokemon_{i+1} = %s WHERE user_id = %s"
                        cursor.execute(query, (pokemon_json, session.get("User_id")))

                connection.commit()
            except Exception as e:
                connection.rollback()
                raise e

            except Exception as e:
                print(f"Database error: {e}")
                return render_template("Teams.html", team=session["team"])
            finally:
                connection.close()
                flash("Team saved!.", "success")
        ###creates team if user doesnt have one
        else:
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO Teams(User_id, Pokemon_1, Pokemon_2, Pokemon_3, Pokemon_4, Pokemon_5, Pokemon_6)"
                        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (
                        session.get("User_id"),
                        json.dumps(team[0]) if team[0] is not None else None,
                        json.dumps(team[1]) if team[1] is not None else None,
                        json.dumps(team[2]) if team[2] is not None else None,
                        json.dumps(team[3]) if team[3] is not None else None,
                        json.dumps(team[4]) if team[4] is not None else None,
                        json.dumps(team[5]) if team[5] is not None else None,
                        ),
                    )
                connection.commit()
            except Exception as e:
                print(f"Database error: {e}")
                return render_template("Teams.html", team=session["team"])
            finally:
                connection.close()
                flash("Team saved!.", "success")
        ###sends message confirming team save in database.
        return render_template("Teams.html", team=session["team"])


    ###for getting users team from database###
    if request.args.get("Load_team_button") == "Load_team":
        connection = get_db()
        result, row = Utils.CheckGetUserTeam(session.get("User_id"))

        ###if users has team in database###
        if result:
            try:
                session["team"] = [
                    json.loads(row['Pokemon_1']) if row['Pokemon_1'] else None,
                    json.loads(row['Pokemon_2']) if row['Pokemon_2'] else None,
                    json.loads(row['Pokemon_3']) if row['Pokemon_3'] else None,
                    json.loads(row['Pokemon_4']) if row['Pokemon_4'] else None,
                    json.loads(row['Pokemon_5']) if row['Pokemon_5'] else None,
                    json.loads(row['Pokemon_6']) if row['Pokemon_6'] else None,
                ]
                flash("Team retrieved!", "success")
            except Exception as e:
                print(f"Database error: {e}")          

        ###if user does not have team in database###
        else:
            flash("No team found for this user.")
        
        return render_template("Teams.html", team=session["team"])
    else:
        return render_template("Teams.html", team=session["team"])












@app.route('/Sign_up', methods=["GET", "POST"])
def Sign_up():
	if request.method == "POST":
		username = request.form["Username"].strip()
		Email = request.form["Email"].strip().lower()
		Password = request.form["Password"]

		if not username or not Email or len(Password) < 8:
			flash("please fill every box")
			return render_template('Sign_up.html')

		connection = get_db()
		try:
			with connection.cursor() as cursor:
				cursor.execute(
					"INSERT INTO Users (Username, Email, Password) "
					"VALUES (%s, %s, %s)",
					(username, Email, generate_password_hash(Password)),
				)
				user_id = cursor.lastrowid
				cursor.execute(
					"INSERT INTO Settings (User_id, Dark_Mode) "
					"VALUES (%s, %s)",
					(user_id, 0,),
				)
			connection.commit()
		except pymysql.err.IntegrityError:
			flash("this email or username is already in use.", "error")
			return render_template('Sign_up.html')
		finally:
			connection.close()

		flash("register complete! proceed to login.", "success")
		return render_template('Sign_up.html')
	else:
		return render_template('Sign_up.html')
print

@app.route('/Log_in', methods=["GET", "POST"])
def Log_in():
	if request.method == "POST":
		Email = request.form["Email"].strip().lower()
		Password = request.form["Password"]
		connection = get_db()
		with connection.cursor() as cursor:
			cursor.execute(
				"SELECT * FROM Users WHERE Email = %s",
				(Email,)
			)
			user = cursor.fetchone()
		connection.close()
		
		if user and check_password_hash(user["Password"], Password):
			session.clear()
			session["User_id"] = user["id"]
			session["Username"] = user["Username"]
			flash(f"welcome {session['Username']}", "success")
			return redirect(url_for('Teams'))
		else:
			print("invalid creds")
			flash("Incorrect username or password.", "error")
			return render_template('Log_in.html')
	else:
		return render_template('Log_in.html')

@app.route('/Log_out')
def Log_out():
	session.clear()
	flash("you have been logged out.", "success")
	return redirect(url_for("Home_page"))


@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)