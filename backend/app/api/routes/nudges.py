"""
LifeSync — Nudge API Routes
"""

from math import ceil
from fastapi import APIRouter, Query
import psycopg2
import psycopg2.extras

from app.services.nudge_service import nudge_service

router = APIRouter(prefix="/nudges", tags=["nudges"])

DB_CONFIG = {
    "host": "localhost", "port": 5432,
    "dbname": "lifesync", "user": "lifesync", "password": "lifesync123",
}


@router.get("")
def list_nudges(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    channel: str = Query(None),
    status: str = Query(None),
    event_type: str = Query(None),
):
    """List all nudges with filters."""
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    where_clauses = []
    params = []

    if channel:
        where_clauses.append("n.channel = %s")
        params.append(channel)
    if status:
        where_clauses.append("n.status = %s")
        params.append(status)
    if event_type:
        where_clauses.append("le.event_type = %s")
        params.append(event_type)

    where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

    cur.execute(f"""
        SELECT COUNT(*) as total
        FROM nudges n
        LEFT JOIN life_events le ON le.id = n.life_event_id
        {where_sql}
    """, params)
    total = cur.fetchone()["total"]

    offset = (page - 1) * page_size
    cur.execute(f"""
        SELECT n.id, n.customer_id, n.life_event_id, n.product_recommended,
               n.message_text, n.channel, n.status, n.sent_at,
               n.responded_at, n.response_type, n.agent_trace,
               c.name as customer_name,
               le.event_type
        FROM nudges n
        JOIN customers c ON c.id = n.customer_id
        LEFT JOIN life_events le ON le.id = n.life_event_id
        {where_sql}
        ORDER BY n.sent_at DESC NULLS LAST
        LIMIT %s OFFSET %s
    """, params + [page_size, offset])

    items = []
    for r in cur.fetchall():
        items.append({
            "id": str(r["id"]),
            "customer_id": str(r["customer_id"]),
            "customer_name": r["customer_name"],
            "life_event_id": str(r["life_event_id"]) if r["life_event_id"] else None,
            "event_type": r["event_type"],
            "product_recommended": r["product_recommended"],
            "message_text": r["message_text"],
            "channel": r["channel"],
            "status": r["status"],
            "sent_at": r["sent_at"].isoformat() if r["sent_at"] else None,
            "responded_at": r["responded_at"].isoformat() if r["responded_at"] else None,
            "response_type": r["response_type"],
            "agent_trace": r["agent_trace"],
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


@router.post("/{nudge_id}/feedback")
def nudge_feedback(nudge_id: str, body: dict):
    """Record customer feedback for a nudge."""
    response_type = body.get("response_type", "IGNORED")
    result = nudge_service.update_nudge_status(nudge_id, response_type)
    return result
