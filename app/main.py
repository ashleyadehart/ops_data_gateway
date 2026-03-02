from fastapi import FastAPI
from dotenv import load_dotenv

from app.core.config import settings
from app.routers.health import router as health_router
from app.routers.intake import router as intake_router
from app.routers.crm_sim import router as crm_sim_router
from app.routers.reports import router as reports_router
from app.routers.batch import router as batch_router

def create_app() -> FastAPI:
    load_dotenv()

    app = FastAPI(title=settings.app_name)
    app.include_router(health_router)
    app.include_router(intake_router)
    app.include_router(crm_sim_router)
    app.include_router(reports_router)
    app.include_router(batch_router)
    return app


app = create_app()