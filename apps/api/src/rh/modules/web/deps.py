"""Dependencies of the web routes: organisation scope (audit F-12, decision 6).

The web client works inside one organisation at a time and sends it as
``X-Organization-Id``. The value is never trusted on its own: on every request it must
be one of the caller's *active* memberships of an *active* agency, otherwise 403
``ORGANIZATION_FORBIDDEN`` (the same answer for an unknown id, a malformed id or
someone else's organisation, so the header cannot be used to probe agencies).

* No header (or the web's citizen sentinel ``personal``): no organisation scope; the
  existing permission rules apply unchanged.
* A valid header: staff reads and actions are narrowed to reports assigned to that
  agency, even for administrators with ``reports:read_all``.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy import select

from rh.core.db import SessionDep
from rh.core.errors import ForbiddenError
from rh.modules.agencies.models import Agency, AgencyMembership
from rh.modules.auth.dependencies import CurrentUser

ORGANIZATION_HEADER = "X-Organization-Id"
#: What the web's mock sends for a citizen (no organisation).
PERSONAL_SCOPE = "personal"


def organization_forbidden() -> ForbiddenError:
    return ForbiddenError(
        "You are not an active member of this organisation.", code="ORGANIZATION_FORBIDDEN"
    )


async def get_organization_scope(
    user: CurrentUser,
    session: SessionDep,
    organization: Annotated[
        str | None,
        Header(
            alias=ORGANIZATION_HEADER,
            max_length=64,
            description=(
                "Optional agency id to work in. Must be one of your active memberships "
                "(403 `ORGANIZATION_FORBIDDEN`). Citizens omit it (or send `personal`)."
            ),
        ),
    ] = None,
) -> uuid.UUID | None:
    if organization is None or organization.strip().lower() in {"", PERSONAL_SCOPE}:
        return None
    try:
        agency_id = uuid.UUID(organization.strip())
    except ValueError:
        raise organization_forbidden() from None
    member = await session.scalar(
        select(AgencyMembership.id)
        .join(Agency, Agency.id == AgencyMembership.agency_id)
        .where(
            AgencyMembership.user_id == user.id,
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.is_active.is_(True),
            Agency.is_active.is_(True),
        )
    )
    if member is None:
        raise organization_forbidden()
    return agency_id


OrganizationScope = Annotated[uuid.UUID | None, Depends(get_organization_scope)]
