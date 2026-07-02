from flask import Flask, render_template, request, jsonify
from chatbot import ask_bot

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():

    data = request.json

    question = data["message"]

    answer = ask_bot(question)

    return jsonify({"response": answer})

if __name__ == "__main__":
    app.run(debug=True)
    