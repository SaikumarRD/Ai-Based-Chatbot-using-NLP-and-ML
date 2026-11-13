"""
Lightweight Flask REST API and Static File Server
Serves the Minimalist 3D Chatbot Frontend and exposes NLP Engine endpoints
"""

import os
import json
import sys

# Ensure root directory is in sys.path to import core
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify, send_from_directory
from core.chatbot_engine import ChatbotEngine

FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
DOMAINS_DIR = os.path.join(BASE_DIR, "dataset", "domains")
DEFAULT_INTENTS = os.path.join(BASE_DIR, "dataset", "intents.json")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")

# Initialize the modular engine with default intents
current_domain_name = "College Admission"
engine = ChatbotEngine(DEFAULT_INTENTS)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response


@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    if os.path.exists(os.path.join(FRONTEND_DIR, path)):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Empty message"}), 400

    result = engine.predict(message)
    return jsonify(result)


@app.route("/api/domains", methods=["GET"])
def get_domains():
    domains = []
    if os.path.exists(DOMAINS_DIR):
        for f in os.listdir(DOMAINS_DIR):
            if f.endswith(".json"):
                path = os.path.join(DOMAINS_DIR, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        d = json.load(file)
                        domains.append({
                            "id": os.path.splitext(f)[0],
                            "name": d.get("domain", f),
                            "bot_name": d.get("bot_name", "AI Assistant"),
                            "welcome_message": d.get("welcome_message", "Hello! How can I help you today?"),
                            "file": f
                        })
                except Exception:
                    pass
    return jsonify({
        "current_domain": current_domain_name,
        "available_domains": domains
    })


@app.route("/api/switch-domain", methods=["POST"])
def switch_domain():
    global current_domain_name
    data = request.get_json(silent=True) or {}
    domain_id = data.get("domain_id", "").strip()

    target_file = os.path.join(DOMAINS_DIR, f"{domain_id}.json")
    if not os.path.exists(target_file):
        return jsonify({"error": f"Domain '{domain_id}' not found"}), 404

    try:
        with open(target_file, "r", encoding="utf-8") as f:
            d = json.load(f)
        engine.load_intents(d)
        current_domain_name = d.get("domain", domain_id)
        return jsonify({
            "success": True,
            "domain": current_domain_name,
            "bot_name": d.get("bot_name", "AI Assistant"),
            "welcome_message": d.get("welcome_message", "Domain loaded successfully! Ask me anything."),
            "num_intents": len(d.get("intents", []))
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload-domain", methods=["POST"])
def upload_domain():
    global current_domain_name
    data = request.get_json(silent=True)
    if not data or "intents" not in data:
        return jsonify({"error": "Invalid format. Expected JSON with 'intents' array"}), 400

    try:
        engine.load_intents(data)
        current_domain_name = data.get("domain", "Custom Domain")
        return jsonify({
            "success": True,
            "domain": current_domain_name,
            "bot_name": data.get("bot_name", "Custom AI Assistant"),
            "welcome_message": data.get("welcome_message", "Custom dataset loaded! How can I help?"),
            "num_intents": len(data.get("intents", []))
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"✨ Starting Minimalist 3D Chatbot Server on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)

