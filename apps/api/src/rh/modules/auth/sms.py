"""Outbound SMS for OTP codes.

Code depends on the :class:`SmsSender` protocol, obtained through the
:func:`get_sms_sender` FastAPI dependency (tests override it with a fake that
captures messages). The implementation is chosen by ``SMS_PROVIDER``:

* ``console`` - :class:`ConsoleSmsSender` writes the message (including the code) to
  the log. Development/test only: with ``ENVIRONMENT=production``
  :func:`get_sms_sender` refuses it (503 ``SMS_UNAVAILABLE``), so a code is never
  written to production logs.
* ``hubtel`` / ``arkesel`` - stubs that answer 503 ``SMS_UNAVAILABLE``. To implement
  one: POST to the gateway's send-SMS API with ``httpx.AsyncClient`` (sender id + API
  credentials from new settings loaded from the secrets manager), raise
  :class:`ServiceUnavailableError` on network / 5xx errors, and never log the message
  body (it contains the code).
"""

from __future__ import annotations

import logging
from typing import Annotated, Protocol

from fastapi import Depends

from rh.core.config import Settings, get_settings
from rh.core.errors import ServiceUnavailableError

logger = logging.getLogger(__name__)


class SmsSender(Protocol):
    async def send(self, phone: str, message: str) -> None:
        """Deliver ``message`` to the E.164 ``phone``; raise ``ServiceUnavailableError``."""
        ...


def mask_phone(phone: str) -> str:
    """``+233241234567`` -> ``+233******567`` (safe for logs)."""
    if len(phone) <= 7:
        return "*" * len(phone)
    return f"{phone[:4]}{'*' * (len(phone) - 7)}{phone[-3:]}"


class ConsoleSmsSender:
    """Logs the SMS instead of sending it. Never use in production."""

    async def send(self, phone: str, message: str) -> None:
        logger.warning(
            "console SMS (not sent): %s",
            message,
            extra={"sms_to": mask_phone(phone), "sms_provider": "console"},
        )


class _NotImplementedSmsSender:
    """Placeholder for a real gateway that has not been implemented yet."""

    provider = "unknown"

    async def send(self, phone: str, message: str) -> None:
        logger.error("SMS provider %s is not implemented", self.provider)
        raise ServiceUnavailableError("SMS delivery is not available.", code="SMS_UNAVAILABLE")


class HubtelSmsSender(_NotImplementedSmsSender):
    """TODO: Hubtel SMS API (https://developers.hubtel.com) - see module docstring."""

    provider = "hubtel"


class ArkeselSmsSender(_NotImplementedSmsSender):
    """TODO: Arkesel SMS API v2 (https://developers.arkesel.com) - see module docstring."""

    provider = "arkesel"


def get_sms_sender(settings: Annotated[Settings, Depends(get_settings)]) -> SmsSender:
    """FastAPI dependency returning the configured :class:`SmsSender`."""
    if settings.sms_provider == "console":
        if settings.is_production:
            logger.error("SMS_PROVIDER=console is not allowed in production")
            raise ServiceUnavailableError("SMS delivery is not available.", code="SMS_UNAVAILABLE")
        return ConsoleSmsSender()
    if settings.sms_provider == "hubtel":
        return HubtelSmsSender()
    return ArkeselSmsSender()


SmsSenderDep = Annotated[SmsSender, Depends(get_sms_sender)]
