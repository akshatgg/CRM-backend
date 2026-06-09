import enum


class Role(str, enum.Enum):
    """The three CRM roles.

    - SUPERADMIN: platform owner (you). Sits above all tenants; organization_id is null.
    - ADMIN:      company/tenant admin. Manages users + data within their own org.
    - USER:       regular member of a tenant. Works with CRM records only.
    """

    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    USER = "user"
