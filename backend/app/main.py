from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.config import get_settings
from app.db import SessionLocal, init_db
from app.models import Agent
from app.routes import agents as agents_routes
from app.routes import auth as auth_routes
from app.routes import calls as calls_routes
from app.routes import webhooks as webhook_routes
from app.security import hash_pin


def _bootstrap_admin() -> None:
    settings = get_settings()
    with SessionLocal() as db:
        has_any = db.scalar(select(Agent).limit(1))
        if has_any:
            return
        admin = Agent(
            name=settings.bootstrap_admin_name,
            pin_hash=hash_pin(settings.bootstrap_admin_pin),
            is_admin=True,
        )
        db.add(admin)
        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    _bootstrap_admin()
    yield


app = FastAPI(
    title="Qkonnect Agent Backend",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz", tags=["meta"])
def healthz() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_routes.router)
app.include_router(agents_routes.router)
app.include_router(calls_routes.router)
app.include_router(webhook_routes.router)
