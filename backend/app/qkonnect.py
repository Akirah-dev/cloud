from urllib.parse import urlencode

import httpx

from app.config import get_settings


class QkonnectError(Exception):
    pass


def build_ctc_url(
    *,
    extension: str,
    agent_mobile: str,
    customer_number: str,
    call_priority: int = 2,
    custom_param_1: str = "NA",
    custom_param_2: str = "NA",
    custom_param_3: str = "NA",
) -> str:
    """Build the Qkonnect Click-to-Call URL.

    Format (from user-provided example):
        https://qkonnect.io/api/ctc-makecall-global.php
        ?api_key=<key>
        &call_priority=2
        &agent=<extension>@<agent_mobile>
        &caller=<customer_mobile>
        &custom_param_1=NA&custom_param_2=NA&custom_param_3=NA
        &extension=<extension>
    """
    settings = get_settings()
    params = {
        "api_key": settings.qkonnect_api_key,
        "call_priority": str(call_priority),
        "agent": f"{extension}@{agent_mobile}",
        "caller": customer_number,
        "custom_param_1": custom_param_1 or "NA",
        "custom_param_2": custom_param_2 or "NA",
        "custom_param_3": custom_param_3 or "NA",
        "extension": extension,
    }
    return f"{settings.qkonnect_ctc_url}?{urlencode(params)}"


async def place_click_to_call(
    *,
    extension: str,
    agent_mobile: str,
    customer_number: str,
    call_priority: int = 2,
    custom_param_1: str = "NA",
    custom_param_2: str = "NA",
    custom_param_3: str = "NA",
    timeout: float = 15.0,
) -> tuple[str, str]:
    """Hit the Qkonnect CTC endpoint. Returns (request_url, response_text)."""
    url = build_ctc_url(
        extension=extension,
        agent_mobile=agent_mobile,
        customer_number=customer_number,
        call_priority=call_priority,
        custom_param_1=custom_param_1,
        custom_param_2=custom_param_2,
        custom_param_3=custom_param_3,
    )
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.get(url)
    if resp.status_code >= 400:
        raise QkonnectError(f"Qkonnect returned HTTP {resp.status_code}: {resp.text[:200]}")
    return url, resp.text


def redact_api_key(url: str) -> str:
    """Strip the api_key query param so URLs are safe to log/echo."""
    import re

    return re.sub(r"(api_key=)[^&]+", r"\1<redacted>", url)
