"""Local QLC+ Web API connection and installation settings."""

import base64
import hashlib
import json
import os
import secrets
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ["LOCALAPPDATA"]) / "QLC DJ"
APP = HERE.parent / "App"
WEB_PORT = 18486
DECK_PORT = 18487
WS_URL = f"ws://127.0.0.1:{WEB_PORT}/qlcplusWS"


def initialize():
    STATE.mkdir(parents=True, exist_ok=True)
    auth_file = STATE / "qlc-auth.txt"
    client_file = STATE / "local-client.json"
    if not client_file.exists() or not auth_file.exists():
        client = secrets.token_urlsafe(32)
        admin = secrets.token_urlsafe(32)

        def line(user, password, level):
            salt = secrets.token_hex(16)
            digest = hashlib.sha256((password + salt).encode()).hexdigest()
            return f"{user}:{digest}:{level}:sha256:{salt}\n"

        auth_file.write_text(line("dj-controller", client, 20) + line("dj-admin", admin, 100),
                             encoding="ascii")
        # The random admin account enables QLC+ authentication. Controllers use level 20.
        client_file.write_text(json.dumps({"password": client}), encoding="ascii")
    return auth_file


def headers():
    credentials = json.loads((STATE / "local-client.json").read_text(encoding="ascii"))
    encoded = base64.b64encode(f"dj-controller:{credentials['password']}".encode()).decode()
    return {"Authorization": f"Basic {encoded}"}
