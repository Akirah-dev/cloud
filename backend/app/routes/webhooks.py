"""Qkonnect CRM webhook receivers.

The 4 hooks documented in the Qkonnect CRM API PDF:
    * Pre CRM API          — fired when a caller dials the virtual number.
    * Get Agent CRM API    — Qkonnect asks us which agent to route to.
    * Agent Answer CRM API — fired when an agent picks up.
    * POST CRM API         — fired at end of call with the full CDR.

Each hook accepts either query params (GET) or form/JSON body (POST/POST JSON) —
Qkonnect's admin UI lets the user pick. We accept all three.
"""

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import verify_webhook_token
from app.models import Agent, Call, WebhookEvent

router = APIRouter(
    prefix="/webhooks/qkonnect",
    tags=["webhooks"],
    dependencies=[Depends(verify_webhook_token)],
)


async def _collect_params(request: Request) -> dict[str, Any]:
    """Merge query params + form body + JSON body into one flat dict."""
    merged: dict[str, Any] = dict(request.query_params)
    if request.method in ("POST", "PUT", "PATCH"):
        ctype = request.headers.get("content-type", "").lower()
        try:
            if "application/json" in ctype:
                body = await request.json()
                if isinstance(body, dict):
                    merged.update({str(k): v for k, v in body.items()})
            elif "form" in ctype or "urlencoded" in ctype or "multipart" in ctype:
                form = await request.form()
                merged.update({str(k): v for k, v in form.items()})
            else:
                raw = await request.body()
                if raw:
                    try:
                        import json

                        body = json.loads(raw)
                        if isinstance(body, dict):
                            merged.update({str(k): v for k, v in body.items()})
                    except Exception:
                        pass
        except Exception:
            pass
    return merged


def _to_dt(val: Any) -> datetime | None:
    if not val:
        return None
    if isinstance(val, datetime):
        return val
    if isinstance(val, int | float):
        try:
            return datetime.utcfromtimestamp(float(val))
        except Exception:
            return None
    s = str(val).strip()
    if not s:
        return None
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%d-%m-%Y %H:%M:%S",
        "%d/%m/%Y %H:%M:%S",
    ):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def _to_int(val: Any) -> int | None:
    if val in (None, "", "null"):
        return None
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return None


def _first(payload: dict[str, Any], *keys: str) -> Any:
    for k in keys:
        if k in payload and payload[k] not in (None, ""):
            return payload[k]
    return None


def _upsert_call(db: Session, call_id: str | None) -> Call:
    call: Call | None = None
    if call_id:
        call = db.scalar(
            select(Call)
            .where(Call.call_id == call_id)
            .order_by(Call.id.desc())
            .limit(1)
        )
    if not call:
        call = Call(call_id=call_id)
        db.add(call)
        db.flush()
    return call


def _match_agent(db: Session, *, mobile: str | None, extension: str | None) -> Agent | None:
    if mobile:
        agent = db.scalar(select(Agent).where(Agent.mobile == mobile))
        if agent:
            return agent
    if extension:
        agent = db.scalar(select(Agent).where(Agent.extension == extension))
        if agent:
            return agent
    return None


def _merge_raw(call: Call, event_type: str, payload: dict[str, Any]) -> None:
    merged = dict(call.raw_payloads or {})
    merged[event_type] = payload
    call.raw_payloads = merged


@router.api_route("/pre", methods=["GET", "POST"])
async def pre_crm(request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    payload = await _collect_params(request)
    call_id = _first(payload, "call_id", "callid", "uniqueid", "unique_id")
    caller = _first(payload, "caller_number", "caller", "from", "callerid", "caller_id")
    call_time = _to_dt(_first(payload, "call_timing", "call_time", "start_time"))

    call = _upsert_call(db, str(call_id) if call_id else None)
    if caller and not call.caller_number:
        call.caller_number = str(caller)
    if call_time and not call.call_start_time:
        call.call_start_time = call_time
    _merge_raw(call, "pre", payload)

    db.add(WebhookEvent(event_type="pre", call_id=call.call_id, payload=payload))
    db.commit()
    return {"ok": True}


@router.api_route("/get-agent", methods=["GET", "POST"])
async def get_agent_crm(request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    """Qkonnect asks us which agent to route a call to.

    We return the agent's mobile (for PSTN bridging) and/or extension. Routing
    logic is intentionally simple for now — pick any active non-admin agent.
    Swap this out for skill-based / round-robin / sticky-agent later.
    """
    payload = await _collect_params(request)
    caller = _first(payload, "caller_number", "caller", "from", "callerid", "caller_id")

    db.add(WebhookEvent(event_type="get_agent", call_id=None, payload=payload))

    agent = db.scalar(
        select(Agent)
        .where(Agent.is_active == True)  # noqa: E712
        .where(Agent.is_admin == False)  # noqa: E712
        .order_by(Agent.id)
        .limit(1)
    )
    db.commit()
    if not agent:
        return {"ok": False, "reason": "no_agents_available"}
    return {
        "ok": True,
        "caller_number": caller,
        "agent_number": agent.mobile,
        "agent_extension": agent.extension,
        "agent_name": agent.name,
        "agent_id": agent.id,
    }


@router.api_route("/answer", methods=["GET", "POST"])
async def answer_crm(request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    payload = await _collect_params(request)
    call_id = _first(payload, "call_id", "callid", "uniqueid", "unique_id")
    caller = _first(payload, "caller_number", "caller", "from")
    agent_number = _first(payload, "agent_number", "agent_mobile", "agent")
    agent_name = _first(payload, "agent_name", "agent_id_name")
    agent_extension = _first(payload, "agent_extension", "extension")
    virtual_number = _first(payload, "virtual_number", "did", "destination")
    call_time = _to_dt(_first(payload, "call_timing", "call_start_time", "start_time"))
    answer_time = _to_dt(_first(payload, "agent_answer_timing", "answer_time", "pickup_time"))

    call = _upsert_call(db, str(call_id) if call_id else None)
    if caller and not call.caller_number:
        call.caller_number = str(caller)
    if agent_number:
        call.agent_number = str(agent_number)
    if agent_name:
        call.agent_name = str(agent_name)
    if virtual_number:
        call.virtual_number = str(virtual_number)
    if call_time and not call.call_start_time:
        call.call_start_time = call_time
    if answer_time:
        call.agent_answer_time = answer_time
        if not call.call_pickup_time:
            call.call_pickup_time = answer_time
    agent = _match_agent(
        db,
        mobile=str(agent_number) if agent_number else None,
        extension=str(agent_extension) if agent_extension else None,
    )
    if agent and not call.agent_id:
        call.agent_id = agent.id
    _merge_raw(call, "answer", payload)
    db.add(WebhookEvent(event_type="answer", call_id=call.call_id, payload=payload))
    db.commit()
    return {"ok": True}


@router.api_route("/post", methods=["GET", "POST"])
async def post_crm(request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    payload = await _collect_params(request)
    call_id = _first(payload, "call_id", "callid", "uniqueid", "unique_id")
    caller = _first(payload, "caller_number", "caller", "from")
    destination = _first(payload, "destination_number", "destination", "did")
    agent_number = _first(payload, "agent_number", "agent_mobile", "agent")
    agent_extension = _first(payload, "agent_extension", "extension")
    recording_url = _first(payload, "call_recording_url", "recording_url", "recording")
    conference_uid = _first(payload, "call_conference_uid", "conference_uid")
    call_action = _first(payload, "call_action", "action")
    last_key = _first(payload, "last_key_pressed", "last_key")
    dtmf = _first(payload, "dtmf_details", "dtmf")

    start = _to_dt(_first(payload, "call_start_time", "start_time"))
    end = _to_dt(_first(payload, "call_end_time", "end_time"))
    pickup = _to_dt(_first(payload, "call_pickup_time", "pickup_time"))
    hangup = _to_dt(_first(payload, "call_hangup_time", "hangup_time"))

    total = _to_int(_first(payload, "total_call_duration", "duration", "total_duration"))
    ivr = _to_int(_first(payload, "ivr_duration"))
    transfer = _to_int(_first(payload, "call_transfer_duration", "transfer_duration"))

    call = _upsert_call(db, str(call_id) if call_id else None)
    if caller:
        call.caller_number = str(caller)
    if destination:
        call.destination_number = str(destination)
    if agent_number:
        call.agent_number = str(agent_number)
    if recording_url:
        call.recording_url = str(recording_url)
    if conference_uid:
        call.conference_uid = str(conference_uid)
    if call_action:
        call.call_action = str(call_action)
    if last_key is not None:
        call.last_key_pressed = str(last_key)
    if dtmf:
        call.dtmf_details = str(dtmf)
    if start:
        call.call_start_time = start
    if end:
        call.call_end_time = end
    if pickup:
        call.call_pickup_time = pickup
    if hangup:
        call.call_hangup_time = hangup
    if total is not None:
        call.total_duration_seconds = total
    if ivr is not None:
        call.ivr_duration_seconds = ivr
    if transfer is not None:
        call.transfer_duration_seconds = transfer

    if not call.agent_id:
        agent = _match_agent(
            db,
            mobile=str(agent_number) if agent_number else None,
            extension=str(agent_extension) if agent_extension else None,
        )
        if agent:
            call.agent_id = agent.id

    _merge_raw(call, "post", payload)
    db.add(WebhookEvent(event_type="post", call_id=call.call_id, payload=payload))
    db.commit()
    return {"ok": True}
