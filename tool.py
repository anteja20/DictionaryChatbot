dictionary = {
    "python": "Python is a high-level programming language.",
    "ai": "Artificial Intelligence is the simulation of human intelligence.",
    "ml": "Machine Learning is a subset of AI.",
    "llm": "Large Language Model is an AI model trained on huge text data.",
    "api": "API stands for Application Programming Interface."
}

def dictionary_tool(word):
    word = word.lower()

    if word in dictionary:
        return dictionary[word]

    return None
