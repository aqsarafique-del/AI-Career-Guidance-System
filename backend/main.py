from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import init_db
from backend.routers.auth import router as auth_router
from backend.routers.profile import router as profile_router
from backend.routers.questionnaire import router as questionnaire_router
from backend.routers.careers import router as careers_router
from backend.routers.recommendations import router as recommendations_router
from backend.routers.pathways import router as pathways_router
from backend.routers.admin import router as admin_router
from backend.routers.health import router as health_router

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def on_startup():
    init_db()
    from backend.database import SessionLocal
    from backend.admin import create_admin_from_env
    with SessionLocal() as db:
        create_admin_from_env(db)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (health_router, auth_router, profile_router, questionnaire_router, careers_router, recommendations_router, pathways_router, admin_router):
    app.include_router(r)
