"""Single import point for every ORM model.

Alembic's ``migrations/env.py`` and the test-suite import this module so that
all tables are registered on ``Base.metadata``. When you add
``rh/modules/<module>/models.py``, import it here, e.g.::

    from rh.modules.auth import models as auth_models  # noqa: F401
    from rh.modules.reports import models as reports_models  # noqa: F401
"""

from __future__ import annotations

from rh.core.db import Base

__all__ = ["Base"]
