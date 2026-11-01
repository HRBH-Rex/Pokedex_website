import requests, pymysql, os
from flask import abort


def get_db():
	return pymysql.connect(
		host=os.environ.get("DB_HOST", "localhost"),
		user=os.environ.get("DB_USER", "flaskuser"),
		password=os.environ.get("DB_PASSWORD", "flaskpass"),
		database=os.environ.get("DB_NAME", "pokedex_prototype"),
		cursorclass=pymysql.cursors.DictCursor,
	)


def GetPokedexJson():
    url = "https://pokeapi.co/api/v2/pokemon?limit=20&offset=0"
    data = requests.get(url)
    data = data.json()
    POKEDEX = data["results"]
    return POKEDEX


def GetExpandedPokedex(POKEDEX):
    results = []
    for i in POKEDEX:
        url = i["url"]
        pokemon = requests.get(url)
        pokemon = pokemon.json()
        results.append(pokemon)
    return results


def GetPokeData(name):
    url = f"https://pokeapi.co/api/v2/pokemon/{name.lower().strip()}"
    data = requests.get(url)
    PokeData = data.json()
    return PokeData


def GetPokeTyping(pokemon):
    if len(pokemon["types"]) == 1:
        type1 = pokemon["types"][0]["type"]["name"]
        return type1, None
    else:
        type1 = pokemon["types"][0]["type"]["name"]
        type2 = pokemon["types"][1]["type"]["name"]
        return type1, type2


def GetPokeSprite(pokemon, style):
    if style == 'default':
        url = pokemon["sprites"]["other"]["official-artwork"]["front_default"]
        return url
    elif style == 'shiny':
        url = pokemon["sprites"]["other"]["official-artwork"]["front_shiny"]
        return url
    elif style == 'pixel':
        url = pokemon["sprites"]["front_default"]
        return url
    elif style == 'gif':
        url = pokemon["sprites"]["versions"]["generation-vii"]["lets-go-pikachu-lets-go-eevee"]["front_default"]
        return url 
    else:
        return


def GetPokeEvoLine(pokemon):
    basic = {"name":"", "sprite":"", "evolves_to":[]}

    url1 = pokemon["species"]["url"]
    data1 = requests.get(url1)
    data1 = data1.json()

    url2 = data1["evolution_chain"]["url"]
    data2 = requests.get(url2)
    data2 = data2.json()

    #gets basic pokemon data
    basic["name"] = data2["chain"]["species"]["name"]
    basicData = GetPokeData(basic["name"])
    basic["sprite"] = GetPokeSprite(basicData, "default")

    #gets every stage 1 pokemon data
    if data2["chain"]["evolves_to"]:
        for i in range(len(data2["chain"]["evolves_to"])):
           
            stage1Name = data2["chain"]["evolves_to"][i]["species"]["name"]
            stage1Data = GetPokeData(stage1Name)
            stage1Sprite = GetPokeSprite(stage1Data, "default")
            basic["evolves_to"].append({})
            basic["evolves_to"][i]["name"] = stage1Name
            basic["evolves_to"][i]["sprite"] = stage1Sprite
            basic["evolves_to"][i]["evolves_to"] = []

            if data2["chain"]["evolves_to"][i]["evolves_to"]:
                for j in range(len(data2["chain"]["evolves_to"][i]["evolves_to"])):

                    stage2Name = data2["chain"]["evolves_to"][i]["evolves_to"][j]["species"]["name"]
                    stage2Data = GetPokeData(stage2Name)
                    stage2Sprite = GetPokeSprite(stage2Data, "default")
                    basic["evolves_to"][i]["evolves_to"].append({})
                    basic["evolves_to"][i]["evolves_to"][j]["name"] = stage2Name
                    basic["evolves_to"][i]["evolves_to"][j]["sprite"] = stage2Sprite
    return [basic]


def CheckGetUserTeam(user_id):
    connection = get_db()
    try:
        with connection.cursor() as cursor:
            query = "SELECT User_id, Pokemon_1, Pokemon_2, Pokemon_3, Pokemon_4, Pokemon_5, Pokemon_6 FROM Teams WHERE User_id = %s"
            cursor.execute(query, (user_id,))
            result = cursor.fetchone()
            if result:
                return True, result
            else:
                return False, None
    except Exception as e:
        raise e
