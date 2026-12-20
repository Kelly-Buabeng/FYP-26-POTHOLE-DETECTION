"""``POST /api/v1/web/enquiries``: the public contact form (audit F-34).

No account needed. Abuse protection: per-IP and per-address rate limits, a honeypot
field (``website``: bots fill it, people never see it; such submissions are answered
the same but not stored), a length cap and a cap on links in the message. Stored only;
nothing is emailed.
"""

from __future__ import annotations

import hashlib
import hmac
import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, status
from pydantic import Field, field_validator

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import ValidationAppError
from rh.core.keys import KeyPurpose, derive_key
from rh.core.ratelimit import RateLimiterDep, client_ip, enforce
from rh.core.schemas import ErrorResponse
from rh.core.web_contract import CamelModel, CamelRequestModel
from rh.modules.auth.validators import normalize_email
from rh.modules.enquiries.models import Enquiry

router = APIRouter(prefix="/web", tags=["web"])

SettingsDep = Annotated[Settings, Depends(get_settings)]
MAX_MESSAGE_LENGTH = 2000
MAX_LINKS = 2
#: Per address, on top of the per-IP limit.
ENQUIRY_EMAIL_RATE = "3/3600"
_LINK = re.compile(r"https?://|www\.", re.IGNORECASE)
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class EnquiryIn(CamelRequestModel):
    email: str = Field(min_length=3, max_length=320)
    topic: Literal["General", "Partnerships", "Accessibility"]
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)
    website: str | None = Field(
        default=None, max_length=200, description="Honeypot. Leave empty (hidden field)."
    )

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return normalize_email(value)

    @field_validator("message")
    @classmethod
    def _message(cls, value: str) -> str:
        value = _CONTROL.sub("", value).strip()
        if not value:
            raise ValueError("Describe your enquiry.")
        return value


class EnquiryAccepted(CamelModel):
    status: Literal["accepted"] = "accepted"


def _ip_hash(ip: str) -> str:
    key = derive_key(KeyPurpose.ENQUIRY_IP_HMAC)
    return hmac.new(key, ip.encode(), hashlib.sha256).hexdigest()


@router.post(
    "/enquiries",
    response_model=EnquiryAccepted,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Send an enquiry (public web form)",
    responses={
        422: {
            "model": ErrorResponse,
            "description": "`VALIDATION_ERROR` or `TOO_MANY_LINKS`.",
        },
        429: {"model": ErrorResponse, "description": "`RATE_LIMITED`, see `Retry-After`."},
        503: {"model": ErrorResponse, "description": "`RATE_LIMITER_UNAVAILABLE`."},
    },
)
async def create_enquiry(
    body: EnquiryIn,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> EnquiryAccepted:
    """No sign-in needed. Stored for the team to read; no email is sent and no reply is
    automatic. `topic`: `General`, `Partnerships` or `Accessibility`; `message` up to
    2000 characters with at most 2 links."""
    ip = client_ip(request)
    await enforce(limiter, "enquiry:ip", ip, settings.rate_limit_enquiry_ip)
    await enforce(limiter, "enquiry:email", body.email, ENQUIRY_EMAIL_RATE)
    if len(_LINK.findall(body.message)) > MAX_LINKS:
        raise ValidationAppError(
            "Too many links in the message.",
            code="TOO_MANY_LINKS",
            details=[{"field": "body.message", "message": f"At most {MAX_LINKS} links."}],
        )
    if body.website:
        # Honeypot filled: answer like a success, store nothing.
        return EnquiryAccepted()
    session.add(
        Enquiry(email=body.email, topic=body.topic, message=body.message, ip_hash=_ip_hash(ip))
    )
    await session.commit()
    return EnquiryAccepted()
