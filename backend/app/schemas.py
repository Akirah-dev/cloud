from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# --- Auth ---


class LoginRequest(BaseModel):
    name: str
    pin: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    agent: "AgentOut"


# --- Agents ---


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    pin: str = Field(..., min_length=4, max_length=12)
    extension: str | None = None
    mobile: str | None = None
    did: str | None = None
    is_admin: bool = False


class AgentUpdate(BaseModel):
    name: str | None = None
    pin: str | None = Field(default=None, min_length=4, max_length=12)
    extension: str | None = None
    mobile: str | None = None
    did: str | None = None
    is_admin: bool | None = None
    is_active: bool | None = None


class AgentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    extension: str | None
    mobile: str | None
    did: str | None
    is_admin: bool
    is_active: bool
    created_at: datetime


TokenResponse.model_rebuild()


# --- Calls ---


class PlaceCallRequest(BaseModel):
    customer_number: str = Field(..., min_length=5, max_length=20)
    call_priority: int = 2
    custom_param_1: str | None = None
    custom_param_2: str | None = None
    custom_param_3: str | None = None


class PlaceCallResponse(BaseModel):
    ok: bool
    qkonnect_response: str | None = None
    request_url: str | None = None


class CallOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    call_id: str | None
    agent_id: int | None
    agent_number: str | None
    agent_name: str | None
    caller_number: str | None
    destination_number: str | None
    virtual_number: str | None
    call_start_time: datetime | None
    call_end_time: datetime | None
    total_duration_seconds: int | None
    call_action: str | None
    recording_url: str | None
    created_at: datetime
