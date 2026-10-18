import requests
from flask import abort


def GetPokedexJson():
    url = "https://pokeapi.co/api/v2/pokemon?limit=100000&offset=0"
    data = requests.get(url)
    data = data.json()
    POKEDEX = data["results"]
    return POKEDEX


def GetPokeData(POKEDEX, name):
    pokemon = next((p for p in POKEDEX if p["name"].lower() == name.lower()), None)
    if not pokemon:
        abort(404)
    url = pokemon["url"]
    data = requests.get(url)
    PokeData = data.json()
    return PokeData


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


def GetPokeTyping(pokemon):
    if len(pokemon["types"]) == 1:
        type1 = pokemon["types"][0]["type"]["name"]
        return [type1]
    else:
        type1 = pokemon["types"][0]["type"]["name"]
        type2 = pokemon["types"][1]["type"]["name"]
        return [type1, type2]



def GetPokeEvoLine(POKEDEX, pokemon):
    basic = {"name":"", "sprite":"", "evolves_to":[]}

    url1 = pokemon["species"]["url"]
    data1 = requests.get(url1)
    data1 = data1.json()

    url2 = data1["evolution_chain"]["url"]
    data2 = requests.get(url2)
    data2 = data2.json()

    #gets basic pokemon data
    basic["name"] = data2["chain"]["species"]["name"]
    basicData = GetPokeData(POKEDEX, basic["name"])
    basic["sprite"] = GetPokeSprite(basicData, "default")

    #gets every stage 1 pokemon data
    if data2["chain"]["evolves_to"]:
        for i in range(len(data2["chain"]["evolves_to"])):
           
            stage1Name = data2["chain"]["evolves_to"][i]["species"]["name"]
            stage1Data = GetPokeData(POKEDEX, stage1Name)
            stage1Sprite = GetPokeSprite(stage1Data, "default")
            basic["evolves_to"].append({})
            basic["evolves_to"][i]["name"] = stage1Name
            basic["evolves_to"][i]["sprite"] = stage1Sprite
            basic["evolves_to"][i]["evolves_to"] = []

            if data2["chain"]["evolves_to"][i]["evolves_to"]:
                for j in range(len(data2["chain"]["evolves_to"][i]["evolves_to"])):

                    stage2Name = data2["chain"]["evolves_to"][i]["evolves_to"][j]["species"]["name"]
                    stage2Data = GetPokeData(POKEDEX, stage2Name)
                    stage2Sprite = GetPokeSprite(stage2Data, "default")
                    print(basic)
                    basic["evolves_to"][i]["evolves_to"].append({})
                    basic["evolves_to"][i]["evolves_to"][j]["name"] = stage2Name
                    basic["evolves_to"][i]["evolves_to"][j]["sprite"] = stage2Sprite

    return [basic]

'''     
horizontal

    vertical
        div mon
            h3 mon["name"]
            img



    vertical
        for stage1 in basic["evolves_into"]:
            horizontal
                div mon
                    h3 stage1["name"]
                    img

                vertical
                    for each stage2 in stage1["evolves_into"]
                        h3 stage1["name"]
                        img
                
'''


def GetPokeMoves(PokeData):
    str

