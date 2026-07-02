import os
from dotenv import load_dotenv
from tool import dictionary_tool

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = "gemini-2.5-flash"


def ask_bot(question):
    answer = dictionary_tool(question)
    if answer:
        return answer

    if not GOOGLE_API_KEY:
        return (
            "I couldn't look that up because the Google API key is not configured. "
            "Please set GOOGLE_API_KEY in your environment or .env."
        )

    try:
        import google.generativeai as genai
    except ImportError:
        return (
            "The Google Generative AI client library is not installed. "
            "Install it with `pip install google-generativeai`."
        )

    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(question)
    return response.text
