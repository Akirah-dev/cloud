from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_agent
from app.models import Agent, Call
from app.qkonnect import QkonnectError, place_click_to_call, redact_api_key
from app.schemas import CallOut, PlaceCallRequest, PlaceCallResponse

router = APIRouter(prefix="/calls", tags=["calls"])


@router.post("", response_model=PlaceCallResponse, status_code=status.HTTP_202_ACCEPTED)
async def place_call(
    body: PlaceCallRequest,
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
) -> PlaceCallResponse:
    if not agent.extension or not agent.mobile:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Agent has no extension or mobile assigned. Ask an admin to configure them.",
        )
    try:
        request_url, response_text = await place_click_to_call(
            extension=agent.extension,
            agent_mobile=agent.mobile,
            customer_number=body.customer_number,
            call_priority=body.call_priority,
            custom_param_1=body.custom_param_1 or "NA",
            custom_param_2=body.custom_param_2 or "NA",
            custom_param_3=body.custom_param_3 or "NA",
        )
    except QkonnectError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(exc)) from exc

    # Record outbound intent. The CDR will be filled in by the POST CRM webhook.
    call = Call(
        agent_id=agent.id,
        agent_name=agent.name,
        agent_number=agent.mobile,
        destination_number=body.customer_number,
        initiated_by_ctc=True,
        ctc_priority=body.call_priority,
        ctc_custom_param_1=body.custom_param_1,
        ctc_custom_param_2=body.custom_param_2,
        ctc_custom_param_3=body.custom_param_3,
    )
    db.add(call)
    db.commit()

    return PlaceCallResponse(
        ok=True,
        qkonnect_response=response_text,
        request_url=redact_api_key(request_url),
    )


@router.get("", response_model=list[CallOut])
def list_calls(
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
    limit: int = Query(50, le=500),
    all_agents: bool = Query(False, description="Admins only: include calls from all agents"),
) -> list[CallOut]:
    stmt = select(Call).order_by(Call.created_at.desc()).limit(limit)
    if not (agent.is_admin and all_agents):
        stmt = stmt.where(Call.agent_id == agent.id)
    rows = db.scalars(stmt).all()
    return [CallOut.model_validate(r) for r in rows]


@router.get("/{call_db_id}", response_model=CallOut)
def get_call(
    call_db_id: int,
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
) -> CallOut:
    call = db.get(Call, call_db_id)
    if not call:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Call not found")
    if call.agent_id != agent.id and not agent.is_admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your call")
    return CallOut.model_validate(call)
