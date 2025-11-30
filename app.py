from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
print("Using API Key:", OPENROUTER_API_KEY[:8] + "..." if OPENROUTER_API_KEY else "None")


@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json()
    content = data.get("content", "")
    question = data.get("question", "")

    if not content or not question:
        return jsonify({"error": "Missing content or question"}), 400
    with open("scraped_content.txt", "w", encoding="utf-8") as f:
        f.write(content)
    # LLM prompt formatting
    prompt = f"Based only on the content below, answer this question in a short and clear way like you're talking to a friend. Keep it to just 3 to 4 sentences.\n\nContent:\n{content}\n\nQuestion: {question}"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "deepseek/deepseek-r1-0528-qwen3-8b:free",
        "messages": [
            { "role": "user", "content": prompt }
        ]
    }

    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)

    if response.status_code != 200:
        return jsonify({"error": "OpenRouter API error", "details": response.text}), 500

    answer = response.json()["choices"][0]["message"]["content"]
    return jsonify({ "answer": answer })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
