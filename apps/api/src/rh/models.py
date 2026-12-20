"""Single import point for every ORM model.

Alembic's ``migrations/env.py`` and the test-suite import this module so that
all tables are registered on ``Base.metadata``; ``rh.main`` imports it too so
every mapper (and cross-module relationships such as ``Report.media``) is
configured in the running app. When you add
``rh/modules/<module>/models.py``, import it here, e.g.::

    from rh.modules.auth import models as auth_models  # noqa: F401
    from rh.modules.reports import models as reports_models  # noqa: F401
"""

from __future__ import annotations

from rh.core.db import Base
from rh.modules.accounts import models as accounts_models  # noqa: F401
from rh.modules.agencies import models as agencies_models  # noqa: F401
from rh.modules.audit import models as audit_models  # noqa: F401
from rh.modules.auth import models as auth_models  # noqa: F401
from rh.modules.engagement import models as engagement_models  # noqa: F401
from rh.modules.enquiries import models as enquiries_models  # noqa: F401
from rh.modules.incidents import models as incidents_models  # noqa: F401
from rh.modules.media import models as media_models  # noqa: F401
from rh.modules.reports import models as reports_models  # noqa: F401
from rh.modules.users import models as users_models  # noqa: F401

__all__ = ["Base"]
