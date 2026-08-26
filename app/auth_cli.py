"""One-time local Google authorization for the MCP plugin."""

import json
import os
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

from app.config import settings
from app.services.google import SCOPES


def token_path() -> Path:
    return Path(os.getenv("GOOGLE_TOKEN_FILE", "work/google-token.json"))


def main() -> None:
    if not settings.oauth_configured:
        raise SystemExit("Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env first.")
    config = {
        "installed": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"],
        }
    }
    flow = InstalledAppFlow.from_client_config(config, SCOPES)
    credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    path = token_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(credentials.to_json(), encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    print(f"Google account connected. Token saved to {path}.")


if __name__ == "__main__":
    main()

