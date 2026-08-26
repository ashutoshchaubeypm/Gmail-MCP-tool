import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    google_client_id: str = os.getenv("GOOGLE_CLIENT_ID", "")
    google_client_secret: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    google_redirect_uri: str = os.getenv(
        "GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/callback"
    )
    session_secret: str = os.getenv("SESSION_SECRET", "dev-only-change-me")
    app_base_url: str = os.getenv("APP_BASE_URL", "http://localhost:8000")
    secure_cookies: bool = os.getenv("SECURE_COOKIES", "false").lower() == "true"

    @property
    def oauth_configured(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)


settings = Settings()

