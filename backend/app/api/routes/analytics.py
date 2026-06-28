"""
LifeSync — Analytics API Routes
"""

from fastapi import APIRouter, Query
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
def get_overview():
    """Get dashboard overview stats."""
    return analytics_service.get_overview()


@router.get("/event-timeline")
def get_event_timeline(days: int = Query(30, ge=1, le=365)):
    """Get daily counts of each event type."""
    return analytics_service.get_event_timeline(days)


@router.get("/funnel")
def get_funnel():
    """Get nudge pipeline funnel."""
    return analytics_service.get_funnel()
