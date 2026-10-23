import os
from flask import Flask, render_template, redirect, url_for, jsonify, flash, abort, request, session
from werkzeug.security import check_password_hash, generate_password_hash
import Utils, requests, pymysql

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
        GetExpandedPokedex=Utils.GetExpandedPokedex,
        GetPokeData=Utils.GetPokeData,
        GetPokeTyping=Utils.GetPokeTyping,
        GetPokeSprite=Utils.GetPokeSprite,
        GetPokeEvoLine=Utils.GetPokeEvoLine,
    )

POKEDEX = Utils.GetPokedexJson()

@app.route('/')
def Home_page():
    session.clear()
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
                flash(f"removed {poke_data["name"]} from team")
                session["team"].pop(index)#if so then removes them
                found = True
                break
        #if not then adds them
        if found == False:
            session["team"].append(poke_data)
            flash(f"added {poke_data["name"]} to team")

        # CRITICAL: Tell Flask the session content has mutated
        session.modified = True

        return render_template("pokemon.html", pokemon=pokemon)
    else:
        return render_template("pokemon.html", pokemon=pokemon)


@app.route("/Teams", methods=["GET", "POST"])
def Teams():
    if "team" not in session:
        print("team reset")
        session["team"] = []

    pokemon = request.form.get('pokemon_name')
    
    if request.method == "POST":
        #if method post is used (add to/remove from party function)
        if pokemon:
            #checks if pokemon is already in team
            found = False
            for index, member in enumerate(session["team"]):
                if member["name"] == pokemon:
                    flash(f"removed {member["name"]} from team")
                    session["team"].pop(index)#if so then removes them
                    found = True
                    break
            #if not then adds them
            if found == False:
                flash(f"added {member["name"]} to team")
                session["team"].append(pokemon)

            # CRITICAL: Tell Flask the session content has mutated
            session.modified = True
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
			print("user found")
			return redirect(url_for('Teams'))
		else:
			print("invalid creds")
			flash("Incorrect username or password.", "error")
			return render_template('Log_in.html')
	else:
		return render_template('Log_in.html')

@app.route('/log_out')
def log_out():
	session.clear()
	flash("you have been logged out.", "success")
	return redirect(url_for("Home_Page"))

































@app.route("/Move_selector")
def Movedex(pokemon):
    return render_template("Movedex.html", pokemon=pokemon)


if __name__ == '__main__':
    app.run(port=5000)