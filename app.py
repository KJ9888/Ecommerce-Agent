from flask import Flask, request, jsonify
from rag import EcommerceAgent

from flask import session

agent = EcommerceAgent()

app = Flask(__name__)
app.secret_key = "my_secret_key"

from flask import render_template

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    query = data.get("query")

    if not query:
        return jsonify({
            "error": "Query is required."
        }), 400

    answer = agent.answer(query, session)

    return jsonify({
        "query": query,
        "answer": answer
    })


if __name__ == "__main__":
    app.run(debug=True)