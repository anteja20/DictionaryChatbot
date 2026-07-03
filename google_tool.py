from urllib.parse import quote_plus

def google_search_tool(query):
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    return f'<a href="{url}" target="_blank">{url}</a>'