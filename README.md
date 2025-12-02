## Project Summary

This repository contains a small Flask-based Python app that bridges a Telegram bot with a Genesys Cloud bot using Genesys Open Messaging. The project includes:

- `Main.py` — Flask app that accepts incoming Telegram webhooks and forwards messages into Genesys Cloud as inbound Open Messaging messages; also receives outbound messages from Genesys and posts them back to the Telegram chat.
- `Test__Post_Webhook.py` — test / example script for posting to webhook endpoints.

In this setup the Telegram bot (created via BotFather) interacts with a Genesys bot flow. The Genesys bot is configured to:

- accept orders from customers and add order records into a Genesys data table,
- respond to general queries such as order status and other informational requests.

Ngrok is used as a simple tunnel to expose your local Flask server to the internet so Telegram and Genesys Cloud can reach your `/telegram` and `/genesys` endpoints.

## Create a Telegram bot with BotFather

1. Open Telegram and start a chat with the BotFather (@BotFather).
2. Send `/newbot` and follow the prompts: give a display name and a unique username (must end with `bot`).
3. BotFather will return an HTTP API token (looks like `123456:ABC-DEF...`). Save this token securely — it is required by `Main.py` as `TELEGRAM_BOT_TOKEN`.

## How the integration works (high level)

1. A user sends a message to your Telegram bot.
2. Telegram forwards the message to your Flask `/telegram` webhook (we expose it using ngrok in local dev).
3. `Main.py` converts the Telegram message into a Genesys Open Messaging inbound message and POSTs it to the Genesys Cloud Conversations API with your `GENESYS_ACCESS_TOKEN`, `GENESYS_REGION`, and `OPEN_MESSAGING_INTEGRATION_ID`.
4. Genesys Cloud processes the inbound message in the bot flow. The bot can store orders in a data table and send back responses.
5. When the bot (or other Genesys component) sends an outbound Open Messaging Text message, Genesys will POST to your configured webhook URL (`/genesys`), and `Main.py` forwards that text back to the originating Telegram chat via the Telegram sendMessage API.

## Local quick start (Windows / PowerShell)

1. Install Python 3.8+ and create a virtual environment (optional):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install flask requests
```

2. Update `Main.py` (or set environment variables) with your:

- `TELEGRAM_BOT_TOKEN` — token from BotFather
- `GENESYS_ACCESS_TOKEN` — OAuth token for Genesys Cloud
- `GENESYS_REGION` — e.g. `mypurecloud.com` or a regional host
- `OPEN_MESSAGING_INTEGRATION_ID` — the integration ID for the Open Messaging integration

Tip: don't commit tokens to source control. Prefer environment variables or a local `.env` file and read them in `Main.py`.

3. Run the Flask app:

```powershell
python Main.py
```

4. Start ngrok (or any HTTPS tunnel) on port 5000 and copy the generated HTTPS URL:

```powershell
# open a separate terminal
ngrok http 5000
```

5. Set the Telegram webhook to point at your ngrok URL + `/telegram`:

```powershell
$ngrokUrl = "https://<your-ngrok-id>.ngrok.io"
Invoke-RestMethod -Method Get -Uri "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook?url=$($ngrokUrl + '/telegram')"
```

Replace `<TELEGRAM_BOT_TOKEN>` and `<your-ngrok-id>` accordingly. You can also visit the setWebhook URL in a browser.

6. Configure Genesys Cloud to POST outbound messages to `https://<your-ngrok-id>.ngrok.io/genesys` (this depends on your Genesys Cloud routing/webhook/integration configuration).

## Security & best practices

- Never commit API tokens or secrets to the repository. Use environment variables or a secret manager.
- Limit token scopes and rotate them regularly.
- In production, replace ngrok with a permanent, secured HTTPS endpoint.

## Behavior & expectations

- The app forwards inbound Telegram messages into Genesys Cloud as Open Messaging inbound messages.
- Outbound Text messages from Genesys Cloud that are routed to the bot integration are forwarded back to Telegram chats by `Main.py`.
- The Genesys bot flow itself (inside Genesys Cloud) is responsible for order-taking, populating the data table, and answering status queries. This repository provides the transport bridge between Telegram and Genesys.



