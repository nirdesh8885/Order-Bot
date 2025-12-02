from flask import Flask, request
import requests
import uuid
from datetime import datetime

app = Flask(__name__)

# 🔑 CONFIGURATION
GENESYS_ACCESS_TOKEN = "dhiK9YWTfY87uEUNBYiGWka95Crhd-lrn_H53cEOfrgZCcUx91VZ7NBcDdJe9PpM7BvLryChYzweuzQR_cshaQ"   # from OAuth client
GENESYS_REGION = "mypurecloud.com"   # e.g. "us-east-1", "mypurecloud.in"
OPEN_MESSAGING_INTEGRATION_ID = "170c9b8d-f8c7-40b7-8833-76653ea4dcd3"
TELEGRAM_BOT_TOKEN = "8491399352:AAFoU9A84a04fQ1rV8OymKh62jMy18jLDbE"     # put your bot token here

# Map Genesys conversationId -> Telegram chat_id
conversation_map = {}


@app.route("/telegram", methods=["POST"])
def telegram_webhook():
    data = request.json
    print(f"From Telegram: {data}")

    # Extract Telegram fields
    message = data.get("message", {})
    telegram_user = message.get("from", {})
    telegram_chat = message.get("chat", {})
    telegram_text = message.get("text", "")

    telegram_chat_id = telegram_chat.get("id")
    first_name = telegram_user.get("first_name", "")
    last_name = telegram_user.get("last_name", "")

    # Build Genesys Open Messaging payload
    payload = {
        "id": str(uuid.uuid4()),
        "channel": {
            "platform": "Open",
            "type": "Private",
            "from": {
                "id": str(telegram_chat_id),
                "firstName": first_name,
                "lastName": last_name
            },
            "to": {
                "id": OPEN_MESSAGING_INTEGRATION_ID
            },
            "time": datetime.utcnow().isoformat() + "Z"
        },
        "type": "Text",
        "text": telegram_text
    }

    # Send to Genesys
    url = f"https://api.{GENESYS_REGION}/api/v2/conversations/messages/inbound/open"
    headers = {
        "Authorization": f"Bearer {GENESYS_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post(url, headers=headers, json=payload)
        resp_json = resp.json()
        print(f"Genesys response: {resp_json}")

        # Store mapping: use conversationId to look up Telegram later
        conv_id = resp_json.get("conversationId")
        if conv_id:
            conversation_map[conv_id] = telegram_chat_id

    except Exception as e:
        print(f"Error sending to Genesys: {e}")

    return "ok", 200


@app.route("/genesys", methods=["POST"])
def genesys_webhook():
    data = request.json
    print(f"From Genesys: {data}")

    # forward ONLY outbound text back to Telegram
    if data.get("type") == "Text" and data.get("direction") == "Outbound":
        text_out = data.get("text") or ""
        chat_id  = data.get("channel", {}).get("to", {}).get("id")  # this is 5658650093 in your logs

        print(f"➡️ Will send to Telegram chat_id={chat_id}: {text_out!r}")

        if text_out and chat_id:
            try:
                telegram_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"  # ✅ correct path
                resp = requests.post(telegram_url, json={"chat_id": int(chat_id), "text": text_out})
                print(f"📤 Telegram response: {resp.status_code} {resp.text}")
            except Exception as e:
                print(f"❌ Error calling Telegram: {e}")
        else:
            print("⚠️ Missing text or chat_id; not sending")

    return "ok", 200



if __name__ == "__main__":
    app.run(port=5000, debug=True)
