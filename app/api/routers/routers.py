from fastapi import APIRouter

from app.auth.routes import router as auth_router
from app.organizations.routes import router as organizations_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(organizations_router)

# CRM domain routers (contacts, companies, leads, deals, activities) are wired
# in here as those feature modules are implemented.
