import requests


def GetPokedexJson():
    url = "https://pokeapi.co/api/v2/pokemon?limit=100000&offset=0"
    data = requests.get(url)
    data = data.json()
    POKEDEX = data["results"]
    return POKEDEX


def GetPokeData(POKEDEX, name):
    pokemon = next((item for item in POKEDEX if item.get("name") == name), None)
    url = pokemon["url"]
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


def GetPokeMoves(PokeData):
    str