import requests

def dictionary_tool(word):
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"

    try:
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            meaning = data[0]["meanings"][0]["definitions"][0]["definition"]
            return meaning
        else:
            return None

    except Exception:
        return "Unable to fetch the meaning. Please try again."
    
    