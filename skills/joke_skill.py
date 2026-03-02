import urllib.request
import json

def execute(context=None):
    """
    Fetches a random joke from the official joke API.
    """
    url = "https://official-joke-api.appspot.com/random_joke"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        setup = data.get('setup', '')
        punchline = data.get('punchline', '')
        
        return f"{setup}\n\n... {punchline}"
        
    except Exception as e:
        return "I tried to think of a joke, but my circuits got crossed."
