import requests


def GetPokedexJson():
    url = "https://pokeapi.co/api/v2/pokemon?limit=100000&offset=0"
    data = requests.get(url)
    data = data.json()
    POKEDEX = data["results"]
    return POKEDEX


def GetPokeData(POKEDEX, name):
    pokemon = next((p for p in POKEDEX if p["name"] == name), None)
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


def GetPokeSprite(style):
    if style == "default":
        url = "pokemon.sprites.other['official-artwork'].front_default"
        return url
    elif style == "shiny":
        url = "pokemon.sprites.other['official-artwork].front_shiny"
        return url
    elif style == "pixel":
        url = "pokemon.sprites.versions.front_default"
        return url
    elif style == "gif":
        url = "pokemon.sprites.versions.generation-vii.lets-go-pikachu-lets-go-eevee.front_default"
        return url
    else:
        return
    
def GetPokeMoves(PokeData):
    str