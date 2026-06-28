"""
LifeSync — Customer API Routes
"""

import uuid
import json
from datetime import datetime
from math import ceil

from fastapi import APIRouter, Query, HTTPException
import psycopg2
import psycopg2.extras

from app.services.event_detector import event_detector

router = APIRouter(prefix="/customers", tags=["customers"])

DB_CONFIG = {
    "host": "localhost", "port": 5432,
    "dbname": "lifesync", "user": "lifesync", "password": "lifesync123",
}


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


@router.get("")
def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    segment: str = Query(None),
    search: str = Query(None),
    has_pending_nudge: bool = Query(None),
):
    """List customers with pagination and filters."""
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    where_clauses = []
    params = []

    if segment:
        where_clauses.append("c.segment = %s")
        params.append(segment)

    if search:
        where_clauses.append("(c.name ILIKE %s OR c.account_number ILIKE %s)")
        params.extend([f"%{search}%", f"%{search}%"])

    where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

    # Count total
    cur.execute(f"SELECT COUNT(*) as total FROM customers c {where_sql}", params)
    total = cur.fetchone()["total"]

    # Fetch page
    offset = (page - 1) * page_size
    cur.execute(f"""
        SELECT c.id, c.account_number, c.name, c.phone, c.segment,
               c.yono_active, c.whatsapp_opted_in, c.kyc_status,
               c.date_of_birth, c.created_at,
               (SELECT event_type FROM life_events WHERE customer_id = c.id
                ORDER BY detected_at DESC LIMIT 1) as latest_event_type,
               (SELECT confidence_score FROM life_events WHERE customer_id = c.id
                ORDER BY detected_at DESC LIMIT 1) as latest_event_confidence,
               (SELECT COUNT(*) FROM nudges WHERE customer_id = c.id
                AND status = 'PENDING') as pending_nudges
        FROM customers c
        {where_sql}
        ORDER BY c.updated_at DESC
        LIMIT %s OFFSET %s
    """, params + [page_size, offset])

    items = []
    for row in cur.fetchall():
        items.append({
            "id": str(row["id"]),
            "account_number": row["account_number"],
            "name": row["name"],
            "phone": row["phone"],
            "segment": row["segment"],
            "yono_active": row["yono_active"],
            "whatsapp_opted_in": row["whatsapp_opted_in"],
            "kyc_status": row["kyc_status"],
            "date_of_birth": str(row["date_of_birth"]) if row["date_of_birth"] else None,
            "latest_event_type": row["latest_event_type"],
            "latest_event_confidence": row["latest_event_confidence"],
            "pending_nudges": row["pending_nudges"],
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


@router.get("/{customer_id}")
def get_customer(customer_id: str):
    """Get full customer profile with events, nudges, and features."""
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # Customer profile
    cur.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
    customer = cur.fetchone()
    if not customer:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    # Features
    cur.execute("SELECT feature_vector FROM customer_features WHERE customer_id = %s", (customer_id,))
    feat_row = cur.fetchone()
    features = feat_row["feature_vector"] if feat_row else {}

    # Life events
    cur.execute("""
        SELECT id, event_type, confidence_score, detected_at, supporting_signals, status, model_version
        FROM life_events WHERE customer_id = %s
        ORDER BY detected_at DESC LIMIT 20
    """, (customer_id,))
    events = []
    for r in cur.fetchall():
        events.append({
            "id": str(r["id"]),
            "event_type": r["event_type"],
            "confidence_score": r["confidence_score"],
            "detected_at": r["detected_at"].isoformat() if r["detected_at"] else None,
            "supporting_signals": r["supporting_signals"] or [],
            "status": r["status"],
            "model_version": r["model_version"],
        })

    # Nudges
    cur.execute("""
        SELECT id, life_event_id, product_recommended, message_text, channel,
               status, sent_at, response_type, agent_trace
        FROM nudges WHERE customer_id = %s
        ORDER BY sent_at DESC NULLS LAST LIMIT 20
    """, (customer_id,))
    nudges = []
    for r in cur.fetchall():
        nudges.append({
            "id": str(r["id"]),
            "life_event_id": str(r["life_event_id"]) if r["life_event_id"] else None,
            "product_recommended": r["product_recommended"],
            "message_text": r["message_text"],
            "channel": r["channel"],
            "status": r["status"],
            "sent_at": r["sent_at"].isoformat() if r["sent_at"] else None,
            "response_type": r["response_type"],
            "agent_trace": r["agent_trace"],
        })

    # Recent transactions
    cur.execute("""
        SELECT id, amount, transaction_type, category, merchant_name, channel,
               balance_after, transaction_date
        FROM transactions WHERE customer_id = %s
        ORDER BY transaction_date DESC LIMIT 50
    """, (customer_id,))
    transactions = []
    for r in cur.fetchall():
        transactions.append({
            "id": str(r["id"]),
            "amount": float(r["amount"]),
            "transaction_type": r["transaction_type"],
            "category": r["category"],
            "merchant_name": r["merchant_name"],
            "channel": r["channel"],
            "balance_after": float(r["balance_after"]) if r["balance_after"] else None,
            "transaction_date": r["transaction_date"].isoformat() if r["transaction_date"] else None,
        })

    cur.close()
    conn.close()

    return {
        "id": str(customer["id"]),
        "account_number": customer["account_number"],
        "name": customer["name"],
        "phone": customer["phone"],
        "email": customer["email"],
        "date_of_birth": str(customer["date_of_birth"]) if customer["date_of_birth"] else None,
        "account_type": customer["account_type"],
        "kyc_status": customer["kyc_status"],
        "segment": customer["segment"],
        "yono_active": customer["yono_active"],
        "whatsapp_opted_in": customer["whatsapp_opted_in"],
        "created_at": customer["created_at"].isoformat() if customer["created_at"] else None,
        "features": features,
        "life_events": events,
        "nudges": nudges,
        "transactions": transactions,
    }


@router.post("/{customer_id}/simulate-transaction")
def simulate_transaction(customer_id: str, body: dict):
    """
    DEMO ENDPOINT: Inject a transaction and run the detection pipeline synchronously.
    This bypasses Kafka for the 60-second demo flow.
    """
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # Verify customer exists
    cur.execute("SELECT id, name FROM customers WHERE id = %s", (customer_id,))
    customer = cur.fetchone()
    if not customer:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    # Get current balance
    cur.execute("""
        SELECT balance_after FROM transactions
        WHERE customer_id = %s ORDER BY transaction_date DESC LIMIT 1
    """, (customer_id,))
    last_txn = cur.fetchone()
    current_balance = float(last_txn["balance_after"]) if last_txn else 100000

    amount = body.get("amount", 1000)
    txn_type = body.get("transaction_type", "DEBIT")
    new_balance = current_balance + amount if txn_type == "CREDIT" else current_balance - amount

    # Insert transaction
    txn_id = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO transactions (id, customer_id, amount, transaction_type, category,
            merchant_name, channel, balance_after, transaction_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        txn_id, customer_id, amount, txn_type,
        body.get("category", "OTHER"),
        body.get("merchant_name", "Simulated Transaction"),
        body.get("channel", "UPI"),
        round(new_balance, 2),
        datetime.now(),
    ))
    conn.commit()
    cur.close()
    conn.close()

    # Run detection pipeline synchronously
    detected_events = event_detector.detect_events(customer_id)

    return {
        "transaction_id": txn_id,
        "features_updated": True,
        "events_detected": detected_events,
    }
