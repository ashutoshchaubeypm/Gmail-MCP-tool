from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from google_auth_oauthlib.flow import Flow
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.services.gmail import discover_candidates, move_to_trash
from app.services.google import SCOPES, credentials_from_session, drive_service, gmail_service, serialize_credentials
from app.services.quota import get_storage_quota
from app.state import get_or_create, remove
from app.web import dashboard, home

app = FastAPI(title="Gmail MCP Tool", version="0.1.0")
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret, https_only=settings.secure_cookies, same_site="lax")


def _flow(state: str | None = None) -> Flow:
    config = {"web": {"client_id": settings.google_client_id, "client_secret": settings.google_client_secret,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": [settings.google_redirect_uri]}}
    return Flow.from_client_config(config, scopes=SCOPES, state=state, redirect_uri=settings.google_redirect_uri)


def _credentials(request: Request):
    data = get_or_create(request.session).credentials
    if not data:
        return None
    return credentials_from_session(data)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    if _credentials(request):
        return RedirectResponse("/dashboard", status_code=303)
    return home(settings.oauth_configured)


@app.get("/auth/login")
def login(request: Request):
    if not settings.oauth_configured:
        return HTMLResponse(home(False, "OAuth credentials are missing."), status_code=503)
    flow = _flow()
    url, state = flow.authorization_url(access_type="offline", prompt="consent", include_granted_scopes="true")
    request.session["oauth_state"] = state
    return RedirectResponse(url)


@app.get("/auth/callback")
def callback(request: Request, code: str, state: str):
    expected = request.session.get("oauth_state")
    if not expected or state != expected:
        raise HTTPException(400, "Invalid OAuth state")
    flow = _flow(state=state)
    flow.fetch_token(code=code)
    get_or_create(request.session).credentials = serialize_credentials(flow.credentials)
    request.session.pop("oauth_state", None)
    return RedirectResponse("/dashboard", status_code=303)


@app.get("/dashboard", response_class=HTMLResponse)
def show_dashboard(request: Request):
    credentials = _credentials(request)
    if not credentials:
        return RedirectResponse("/", status_code=303)
    quota = get_storage_quota(drive_service(credentials))
    user_state = get_or_create(request.session)
    candidates = user_state.candidates
    notice = user_state.notice
    user_state.notice = ""
    return dashboard(quota, candidates, notice)


@app.post("/scan")
def scan(request: Request):
    credentials = _credentials(request)
    if not credentials:
        return RedirectResponse("/", status_code=303)
    found = discover_candidates(gmail_service(credentials))
    user_state = get_or_create(request.session)
    user_state.candidates = [candidate.as_dict() for candidate in found]
    user_state.notice = f"Scan complete: {len(found)} candidates found."
    return RedirectResponse("/dashboard", status_code=303)


@app.post("/messages/{message_id}/trash")
def trash_message(message_id: str, request: Request):
    credentials = _credentials(request)
    if not credentials:
        return RedirectResponse("/", status_code=303)
    user_state = get_or_create(request.session)
    candidates = user_state.candidates
    candidate = next((item for item in candidates if item["id"] == message_id), None)
    if not candidate or candidate["decision"] == "protected":
        raise HTTPException(403, "Message is not an actionable reviewed candidate")
    move_to_trash(gmail_service(credentials), message_id)
    user_state.candidates = [item for item in candidates if item["id"] != message_id]
    user_state.notice = "Message moved to Trash. Gmail's normal Trash retention applies."
    return RedirectResponse("/dashboard", status_code=303)


@app.post("/auth/logout")
def logout(request: Request):
    remove(request.session)
    request.session.clear()
    return RedirectResponse("/", status_code=303)
