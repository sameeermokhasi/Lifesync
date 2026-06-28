"""
LifeSync — Nudge Service
Creates nudge records, triggers agent pipeline, updates statuses.
"""

import uuid
import json
import sys
import os
from datetime import datetime

import psycopg2
import psycopg2.extras

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from agents.graph import process_event


class NudgeService:
    """Manages nudge creation and agent pipeline execution."""

    def __init__(self):
        self.db_config = {
            "host": "localhost",
            "port": 5432,
            "dbname": "lifesync",
            "user": "lifesync",
            "password": "lifesync123",
        }

    def _get_conn(self):
        return psycopg2.connect(**self.db_config)

    def trigger_agent_pipeline(self, event_id: str, conn=None) -> dict:
        """Run the full agent pipeline for a life event."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        try:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Get event details
            cur.execute("""
                SELECT le.*, c.name, c.account_number, c.phone, c.email,
                       c.date_of_birth, c.account_type, c.kyc_status, c.segment,
                       c.yono_active, c.whatsapp_opted_in
                FROM life_events le
                JOIN customers c ON c.id = le.customer_id
                WHERE le.id = %s
            """, (event_id,))

            row = cur.fetchone()
            if not row:
                return {"error": "Event not found"}

            # Build customer profile
            customer = {
                "id": str(row["customer_id"]),
                "name": row["name"],
                "account_number": row["account_number"],
                "phone": row["phone"],
                "email": row["email"],
                "date_of_birth": str(row["date_of_birth"]) if row["date_of_birth"] else None,
                "account_type": row["account_type"],
                "kyc_status": row["kyc_status"],
                "segment": row["segment"],
                "yono_active": row["yono_active"],
                "whatsapp_opted_in": row["whatsapp_opted_in"],
            }

            # Build event dict
            event = {
                "id": str(row["id"]),
                "event_type": row["event_type"],
                "confidence_score": row["confidence_score"],
                "supporting_signals": row["supporting_signals"] or [],
            }

            # Get features
            cur.execute("""
                SELECT feature_vector FROM customer_features
                WHERE customer_id = %s
            """, (str(row["customer_id"]),))
            feat_row = cur.fetchone()
            features = feat_row["feature_vector"] if feat_row else {}
            if isinstance(features, str):
                features = json.loads(features)

            # Run agent pipeline
            result = process_event(event, customer, features)

            # Create nudge if pipeline completed successfully
            nudge_id = None
            final_nudge = result.get("final_nudge", {})

            if final_nudge and final_nudge.get("message_text"):
                nudge_id = str(uuid.uuid4())
                channel = result.get("selected_channel", {}).get("primary_channel", "SMS")

                cur.execute("""
                    INSERT INTO nudges (id, customer_id, life_event_id, product_recommended,
                        message_text, channel, status, sent_at, agent_trace)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    nudge_id, str(row["customer_id"]), event_id,
                    final_nudge.get("product_recommended", ""),
                    final_nudge.get("message_text", ""),
                    channel, "SENT", datetime.now(),
                    json.dumps(result.get("execution_trace", []))
                ))

                # Update event status
                cur.execute("""
                    UPDATE life_events SET status = 'ACTIONED' WHERE id = %s
                """, (event_id,))

                conn.commit()

            cur.close()

            return {
                "event_id": event_id,
                "agent_trace": result.get("execution_trace", []),
                "nudge_created": nudge_id is not None,
                "nudge_id": nudge_id,
                "final_nudge": final_nudge,
                "message": "Agent pipeline completed successfully",
            }

        except Exception as e:
            import traceback
            traceback.print_exc()
            return {"error": str(e)}
        finally:
            if own_conn:
                conn.close()

    def update_nudge_status(self, nudge_id: str, response_type: str, conn=None) -> dict:
        """Update nudge status based on customer feedback."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        try:
            cur = conn.cursor()
            status_map = {
                "ACCEPTED": "ACCEPTED",
                "REJECTED": "REJECTED",
                "OPTED_OUT": "OPTED_OUT",
                "IGNORED": "DELIVERED",
            }
            new_status = status_map.get(response_type, "DELIVERED")

            cur.execute("""
                UPDATE nudges SET status = %s, responded_at = %s, response_type = %s
                WHERE id = %s
                RETURNING customer_id
            """, (new_status, datetime.now(), response_type, nudge_id))

            result = cur.fetchone()

            # If opted out, update customer preference
            if response_type == "OPTED_OUT" and result:
                cur.execute("""
                    UPDATE customers SET whatsapp_opted_in = false WHERE id = %s
                """, (result[0],))

            conn.commit()
            cur.close()
            return {"nudge_id": nudge_id, "status": new_status}
        finally:
            if own_conn:
                conn.close()


# Singleton
nudge_service = NudgeService()
