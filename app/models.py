"""Single import surface for Alembic autogenerate.

Importing this module registers every ORM model on ``Base.metadata``. Add new
feature models here as they are implemented so migrations can see them.
"""

from app.core.database import Base  # noqa: F401
from app.auth.models import User  # noqa: F401
from app.organizations.models import Organization  # noqa: F401

# CRM domain models (contacts, companies, leads, deals, activities) are added
# here once those feature modules are implemented.

__all__ = ["Base", "User", "Organization"]
