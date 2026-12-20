"""Outbound account email, behind a provider interface (decision 7).

Code depends on the :class:`EmailSender` protocol, obtained through the
:func:`get_email_sender` FastAPI dependency (tests override it with a fake that captures
messages). ``EMAIL_PROVIDER``:

* ``console`` - :class:`ConsoleEmailSender` writes the message (including the code) to the
  log. Development/test only: with ``ENVIRONMENT=production`` :func:`get_email_sender`
  refuses it (503 ``EMAIL_UNAVAILABLE``), so a code never reaches production logs.
* ``none`` - every account email route answers 503 ``EMAIL_UNAVAILABLE``.

No real provider is integrated yet. To add one, implement :class:`EmailSender` with
``httpx.AsyncClient`` against the provider's API (credentials from the secrets manager),
raise :class:`ServiceUnavailableError` on failure, and never log the body.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Annotated, Protocol

from fastapi import Depends

from rh.core.config import Settings, get_settings
from rh.core.errors import ServiceUnavailableError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EmailMessage:
    to: str
    subject: str
    body: str


class EmailSender(Protocol):
    async def send(self, message: EmailMessage) -> None:
        """Deliver ``message``; raise ``ServiceUnavailableError`` when it cannot."""
        ...


def mask_email(email: str) -> str:
    """``ama@example.com`` -> ``a***@example.com`` (safe for logs)."""
    local, _, domain = email.partition("@")
    return f"{local[:1]}***@{domain}" if domain else "***"


def email_unavailable() -> ServiceUnavailableError:
    return ServiceUnavailableError("Email delivery is not available.", code="EMAIL_UNAVAILABLE")


class ConsoleEmailSender:
    """Logs the email instead of sending it. Never use in production."""

    async def send(self, message: EmailMessage) -> None:
        logger.warning(
            "console email (not sent): %s | %s",
            message.subject,
            message.body,
            extra={"email_to": mask_email(message.to), "email_provider": "console"},
        )


def get_email_sender(settings: Annotated[Settings, Depends(get_settings)]) -> EmailSender:
    """FastAPI dependency returning the configured :class:`EmailSender`."""
    if settings.email_provider == "console":
        if settings.is_production:
            logger.error("EMAIL_PROVIDER=console is not allowed in production")
            raise email_unavailable()
        return ConsoleEmailSender()
    # Refuse up front (before looking up the address), so an unavailable provider
    # answers the same for registered and unknown addresses.
    raise email_unavailable()


EmailSenderDep = Annotated[EmailSender, Depends(get_email_sender)]
