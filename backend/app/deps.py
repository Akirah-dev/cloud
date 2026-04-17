from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db import get_db
from app.models import Agent
from app.security import decode_access_token


def get_current_agent(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Agent:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_access_token(token)
    except Exception as exc:  # pragma: no cover - surface as 401
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token") from exc
    try:
        agent_id = int(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token subject") from exc
    agent = db.get(Agent, agent_id)
    if not agent or not agent.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Agent not found or disabled")
    return agent


def require_admin(agent: Agent = Depends(get_current_agent)) -> Agent:
    if not agent.is_admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin role required")
    return agent


def verify_webhook_token(
    x_webhook_token: str | None = Header(default=None, alias="X-Webhook-Token"),
    settings: Settings = Depends(get_settings),
) -> None:
    expected = settings.webhook_shared_token
    if not expected:
        # No shared token configured → webhook auth disabled (dev mode).
        return
    if x_webhook_token != expected:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid webhook token")
