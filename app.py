"""Sentinella Edge Gateway.

A standalone, stateless artifact that sits between the edge application and the
cloud backend. It owns no storage and applies no business logic — it attaches the
forwarding headers and relays every request verbatim to the backend.

    BACKEND_URL=http://localhost:8080 PORT=5001 python app.py
"""
import os
from dotenv import load_dotenv

load_dotenv()

from flask import Flask
from gateway.api import gateway_api

app = Flask(__name__)
app.register_blueprint(gateway_api)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=True)
