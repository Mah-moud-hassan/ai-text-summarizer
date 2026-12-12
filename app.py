"""Briefly — Text Summarizer web app (Flask).

Run:  python app.py   then open http://127.0.0.1:5002
Port 5002 is used on purpose so it never clashes with other
course projects that run on the Flask default port 5000.
"""

from flask import Flask, jsonify, render_template, request

from summarizer import summarize

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    ratio = data.get("ratio", 0.3)
    try:
        result = summarize(text, ratio=ratio)
    except (ValueError, TypeError) as error:
        return jsonify(error=str(error)), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=True)
