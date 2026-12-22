import os
import base64
import io
from flask import Flask, request, jsonify, send_from_directory
import requests

app = Flask(__name__, static_folder="static")

BOT_TOKEN = os.environ.get("BOT_TOKEN")
OWNER_CHAT_ID = os.environ.get("OWNER_CHAT_ID")


@app.route("/")
def index():
    response = send_from_directory("static", "capture.html")
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


@app.route("/api/photo", methods=["POST"])
def receive_photo():
    data = request.get_json(silent=True) or {}
    image_data_url = data.get("image")
    filter_name = data.get("filter", "unknown")

    if not image_data_url or "," not in image_data_url:
        return jsonify({"ok": False, "error": "no image provided"}), 400

    header, b64data = image_data_url.split(",", 1)
    try:
        image_bytes = base64.b64decode(b64data)
    except Exception:
        return jsonify({"ok": False, "error": "invalid image data"}), 400

    if not BOT_TOKEN or not OWNER_CHAT_ID:
        return jsonify({"ok": False, "error": "server not configured"}), 500

    telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    files = {"photo": ("capture.jpg", io.BytesIO(image_bytes), "image/jpeg")}
    payload = {
        "chat_id": OWNER_CHAT_ID,
        "caption": f"Filter used: {filter_name}",
    }

    try:
        resp = requests.post(telegram_url, data=payload, files=files, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        return jsonify({"ok": False, "error": f"telegram send failed: {e}"}), 502

    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
