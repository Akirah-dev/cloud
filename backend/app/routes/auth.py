from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_agent
from app.models import Agent
from app.schemas import AgentOut, LoginRequest, TokenResponse
from app.security import create_access_token, verify_pin

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    agent = db.scalar(select(Agent).where(Agent.name == body.name))
    if not agent or not agent.is_active or not verify_pin(body.pin, agent.pin_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid name or PIN")
    token, ttl = create_access_token(agent.id, extra={"name": agent.name, "admin": agent.is_admin})
    return TokenResponse(
        access_token=token,
        expires_in=ttl,
        agent=AgentOut.model_validate(agent),
    )


@router.get("/me", response_model=AgentOut)
def me(agent: Agent = Depends(get_current_agent)) -> AgentOut:
    return AgentOut.model_validate(agent)
