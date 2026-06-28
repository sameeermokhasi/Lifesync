"""
LifeSync — Life Events API Routes
"""

from math import ceil
from fastapi import APIRouter, Query
import psycopg2
import psycopg2.extras

from app.services.nudge_service import nudge_service

router = APIRouter(prefix="/events", tags=["events"])

DB_CONFIG = {
    "host": "localhost", "port": 5432,
    "dbname": "lifesync", "user": "lifesync", "password": "lifesync123",
}


@router.get("")
def list_events(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    event_type: str = Query(None),
    status: str = Query(None),
    confidence_min: float = Query(None),
    customer_segment: str = Query(None),
):
    """List all life events with filters."""
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    where_clauses = []
    params = []

    if event_type:
        where_clauses.append("le.event_type = %s")
        params.append(event_type)
    if status:
        where_clauses.append("le.status = %s")
        params.append(status)
    if confidence_min:
        where_clauses.append("le.confidence_score >= %s")
        params.append(confidence_min)
    if customer_segment:
        where_clauses.append("c.segment = %s")
        params.append(customer_segment)

    where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

    # Count
    cur.execute(f"""
        SELECT COUNT(*) as total
        FROM life_events le
        JOIN customers c ON c.id = le.customer_id
        {where_sql}
    """, params)
    total = cur.fetchone()["total"]

    # Fetch
    offset = (page - 1) * page_size
    cur.execute(f"""
        SELECT le.id, le.customer_id, le.event_type, le.confidence_score,
               le.detected_at, le.supporting_signals, le.status, le.model_version,
               c.name as customer_name, c.account_number as customer_account,
               c.segment as customer_segment,
               (SELECT status FROM nudges WHERE life_event_id = le.id
                ORDER BY sent_at DESC LIMIT 1) as nudge_status
        FROM life_events le
        JOIN customers c ON c.id = le.customer_id
        {where_sql}
        ORDER BY le.detected_at DESC
        LIMIT %s OFFSET %s
    """, params + [page_size, offset])

    items = []
    for r in cur.fetchall():
        signals = r["supporting_signals"] or []
        top_features = []
        if isinstance(signals, list):
            for s in signals[:3]:
                if isinstance(s, dict):
                    top_features.append({
                        "label": s.get("label", s.get("feature", "")),
                        "value": s.get("value", 0),
                    })
                elif isinstance(s, str):
                    top_features.append({"label": s, "value": 0})

        items.append({
            "id": str(r["id"]),
            "customer_id": str(r["customer_id"]),
            "customer_name": r["customer_name"],
            "customer_account": r["customer_account"],
            "customer_segment": r["customer_segment"],
            "event_type": r["event_type"],
            "confidence_score": r["confidence_score"],
            "detected_at": r["detected_at"].isoformat() if r["detected_at"] else None,
            "supporting_signals": signals,
            "status": r["status"],
            "model_version": r["model_version"],
            "top_features": top_features,
            "nudge_status": r["nudge_status"],
        })

    cur.close()
    conn.close()

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size),
    }


@router.post("/{event_id}/action")
def action_event(event_id: str):
    """Trigger the agent pipeline for a specific life event."""
    result = nudge_service.trigger_agent_pipeline(event_id)

    if "error" in result and result["error"]:
        return {"error": result["error"]}, 400

    return result
