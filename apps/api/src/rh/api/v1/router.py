"""Aggregate router for API v1, mounted at ``settings.api_v1_prefix`` (``/api/v1``).

To add a module's routes, define ``router = APIRouter(prefix="/reports", tags=["reports"])``
in ``rh/modules/<module>/api.py`` and include it here::

    from rh.modules.reports.api import router as reports_router

    api_router.include_router(reports_router)

Also add the tag to ``OPENAPI_TAGS`` in ``rh/main.py`` so it gets a description in the docs.
"""

from __future__ import annotations

from fastapi import APIRouter

from rh.core.schemas import COMMON_ERROR_RESPONSES
from rh.modules.accounts.api import router as accounts_router
from rh.modules.accounts.api import web_router as invitations_router
from rh.modules.auth.api import router as auth_router
from rh.modules.engagement.api import router as engagement_router
from rh.modules.enquiries.api import router as enquiries_router
from rh.modules.health.api import router as health_router
from rh.modules.media.api import router as media_router
from rh.modules.reports.api import categories_router as report_categories_router
from rh.modules.reports.api import router as reports_router
from rh.modules.users.api import roles_router
from rh.modules.users.api import router as users_router
from rh.modules.web.api import router as web_router

api_router = APIRouter(responses=COMMON_ERROR_RESPONSES)

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(accounts_router)
api_router.include_router(users_router)
api_router.include_router(roles_router)
api_router.include_router(report_categories_router)
api_router.include_router(reports_router)
api_router.include_router(media_router)
api_router.include_router(web_router)
api_router.include_router(invitations_router)
api_router.include_router(engagement_router)
api_router.include_router(enquiries_router)
