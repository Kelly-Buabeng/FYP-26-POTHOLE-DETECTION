"""Audit logging. Any module may call :func:`record_audit`.

Usage (inside a service, before its ``commit()``)::

    from rh.modules.audit.service import record_audit

    await record_audit(
        session,
        action="report.created",
        entity_type="report",
        entity_id=report.id,
        actor_user_id=user.id,
        details={"reference": report.reference},
        request=request,
    )
    await session.commit()

The row is only *added* to the session; it is committed (or rolled back) with the
caller's unit of work, so the audit entry and the change it describes are atomic.
Never put secrets (passwords, tokens, OTPs) in ``details``.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.logging import get_request_id
from rh.modules.audit.models import AuditLog

_MAX_USER_AGENT = 512


async def record_audit(
    session: AsyncSession,
    *,
    action: str,
    entity_type: str,
    entity_id: uuid.UUID | str | None,
    actor_user_id: uuid.UUID | None = None,
    details: dict[str, Any] | None = None,
    request: Request | None = None,
) -> AuditLog:
    """Add (do not commit) an :class:`AuditLog` row and return it."""
    ip_address: str | None = None
    user_agent: str | None = None
    if request is not None:
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        if user_agent:
            user_agent = user_agent[:_MAX_USER_AGENT]

    entry = AuditLog(
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        actor_user_id=actor_user_id,
        details=details,
        request_id=get_request_id(),
        ip_address=ip_address[:45] if ip_address else None,
        user_agent=user_agent,
    )
    session.add(entry)
    return entry
