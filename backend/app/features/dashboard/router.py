from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User
from app.features.dashboard.schemas import (
    DashboardSummaryResponse,
)
from app.features.dashboard.service import (
    get_dashboard_summary,
)


router = APIRouter(
    prefix="/api/v1/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "",
    response_model=DashboardSummaryResponse,
)
def dashboard_summary(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> DashboardSummaryResponse:
    return get_dashboard_summary(
        db,
        current_user=current_user,
    )