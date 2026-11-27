from fastapi import FastAPI
from app.core.config import settings
from app.core.errors import configure_error_handling
from app.core.health import router as health_router
from app.core.logging_config import configure_application_logging
from app.core.security import configure_security_middleware
from app.features.workspace.router import router as workspace_router
from app.features.auth.router import router as auth_router
from app.features.dashboard.router import router as dashboard_router
from app.features.resume.router import router as resume_router
from app.features.analysis.router import router as analysis_router
from app.features.job_description.router import (
    router as job_description_router,
)
from app.features.roadmap.router import (
    router as roadmap_router,
)
from app.features.ai_coach.router import (
    router as ai_coach_router,
)
configure_application_logging(settings.log_level)
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="1.0.0",
)
configure_error_handling(app)
configure_security_middleware(app, settings)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(workspace_router)
app.include_router(dashboard_router)
app.include_router(resume_router)
app.include_router(job_description_router)
app.include_router(analysis_router)
app.include_router(
    roadmap_router
)

app.include_router(
    ai_coach_router
)
  

@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "healthy",
    }
