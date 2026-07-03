from flask import Flask, render_template, request, jsonify
from chatbot import ask_bot

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    question = data.get("message", "")
    model_mode = data.get("modelMode", "auto")

    try:
        result = ask_bot(question, model_mode=model_mode)
    except Exception as e:
        error_text = str(e)
        status_code = 500
        if "quota" in error_text.lower() or "rate limit" in error_text.lower() or "429" in error_text:
            status_code = 429
            user_message = "API quota exceeded. Please check your plan/billing or retry later."
        else:
            user_message = "Sorry, the server encountered an error. Please try again."

        return jsonify({
            "response": user_message,
            "model": "unknown",
            "error": error_text
        }), status_code

    if isinstance(result, dict):
        return jsonify(result)
    return jsonify({"response": result, "model": "unknown"})

if __name__ == "__main__":
    app.run(debug=True)
    