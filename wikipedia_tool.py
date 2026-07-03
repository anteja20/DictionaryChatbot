import wikipediaapi

wiki = wikipediaapi.Wikipedia(
    language="en",
    user_agent="DictionaryChatbot/1.0 (student project)"
)

def wikipedia_tool(query):
    page = wiki.page(query.strip())

    if page.exists():
        return page.summary[:1000]

    # Try Title Case if not found
    page = wiki.page(query.title())

    if page.exists():
        return page.summary[:1000]

    return "Wikipedia page not found."
