"""
LifeSync — Analytics Service
Aggregation queries for dashboard stats, timelines, and funnels.
"""

from datetime import datetime, timedelta

import psycopg2
import psycopg2.extras


class AnalyticsService:
    """Provides aggregated analytics data."""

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

    def get_overview(self, conn=None) -> dict:
        """Get dashboard overview stats."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        try:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Total customers
            cur.execute("SELECT COUNT(*) as count FROM customers")
            total_customers = cur.fetchone()["count"]

            # Events today
            cur.execute("""
                SELECT COUNT(*) as count FROM life_events
                WHERE detected_at >= CURRENT_DATE
            """)
            events_today = cur.fetchone()["count"]

            # Events 7d
            cur.execute("""
                SELECT COUNT(*) as count FROM life_events
                WHERE detected_at >= NOW() - INTERVAL '7 days'
            """)
            events_7d = cur.fetchone()["count"]

            # Nudges sent 7d
            cur.execute("""
                SELECT COUNT(*) as count FROM nudges
                WHERE sent_at >= NOW() - INTERVAL '7 days'
                AND status != 'PENDING'
            """)
            nudges_sent_7d = cur.fetchone()["count"]

            # Acceptance rate
            cur.execute("""
                SELECT
                    COUNT(*) FILTER (WHERE status = 'ACCEPTED') as accepted,
                    COUNT(*) FILTER (WHERE status IN ('ACCEPTED', 'REJECTED', 'OPTED_OUT')) as total
                FROM nudges
                WHERE sent_at >= NOW() - INTERVAL '30 days'
            """)
            rate_row = cur.fetchone()
            acceptance_rate = round(
                (rate_row["accepted"] / max(rate_row["total"], 1)) * 100, 1
            )

            # Top events by frequency
            cur.execute("""
                SELECT event_type, COUNT(*) as count
                FROM life_events
                WHERE detected_at >= NOW() - INTERVAL '30 days'
                GROUP BY event_type
                ORDER BY count DESC
            """)
            top_events = [{"event_type": r["event_type"], "count": r["count"]} for r in cur.fetchall()]

            # Conversion by channel
            cur.execute("""
                SELECT channel,
                    COUNT(*) as sent,
                    COUNT(*) FILTER (WHERE status = 'ACCEPTED') as accepted
                FROM nudges
                WHERE sent_at >= NOW() - INTERVAL '30 days'
                AND status != 'PENDING'
                GROUP BY channel
            """)
            conversion = {}
            for r in cur.fetchall():
                conversion[r["channel"]] = {
                    "sent": r["sent"],
                    "accepted": r["accepted"],
                    "rate": round((r["accepted"] / max(r["sent"], 1)) * 100, 1),
                }

            # Model performance
            cur.execute("""
                SELECT DISTINCT ON (event_type) event_type, f1_score, precision_score, recall_score
                FROM model_metrics
                ORDER BY event_type, trained_at DESC
            """)
            model_perf = {}
            for r in cur.fetchall():
                model_perf[r["event_type"]] = {
                    "f1": r["f1_score"],
                    "precision": r["precision_score"],
                    "recall": r["recall_score"],
                }

            cur.close()

            return {
                "total_customers": total_customers,
                "events_detected_today": events_today,
                "events_detected_7d": events_7d,
                "nudges_sent_7d": nudges_sent_7d,
                "nudge_acceptance_rate": acceptance_rate,
                "top_events_by_frequency": top_events,
                "conversion_by_channel": conversion,
                "model_performance": model_perf,
            }
        finally:
            if own_conn:
                conn.close()

    def get_event_timeline(self, days: int = 30, conn=None) -> list:
        """Get daily counts of each event type over last N days."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        try:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT DATE(detected_at) as date, event_type, COUNT(*) as count
                FROM life_events
                WHERE detected_at >= NOW() - INTERVAL '%s days'
                GROUP BY DATE(detected_at), event_type
                ORDER BY date
            """, (days,))

            results = [
                {"date": str(r["date"]), "event_type": r["event_type"], "count": r["count"]}
                for r in cur.fetchall()
            ]
            cur.close()
            return results
        finally:
            if own_conn:
                conn.close()

    def get_funnel(self, conn=None) -> list:
        """Get the nudge pipeline funnel: detected → actioned → sent → delivered → accepted."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        try:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Detected events
            cur.execute("SELECT COUNT(*) as count FROM life_events")
            detected = cur.fetchone()["count"]

            # Actioned events
            cur.execute("SELECT COUNT(*) as count FROM life_events WHERE status = 'ACTIONED'")
            actioned = cur.fetchone()["count"]

            # Nudges created
            cur.execute("SELECT COUNT(*) as count FROM nudges")
            nudge_total = cur.fetchone()["count"]

            # Sent
            cur.execute("SELECT COUNT(*) as count FROM nudges WHERE status != 'PENDING'")
            sent = cur.fetchone()["count"]

            # Delivered
            cur.execute("""
                SELECT COUNT(*) as count FROM nudges
                WHERE status IN ('DELIVERED', 'READ', 'ACCEPTED', 'REJECTED')
            """)
            delivered = cur.fetchone()["count"]

            # Accepted
            cur.execute("SELECT COUNT(*) as count FROM nudges WHERE status = 'ACCEPTED'")
            accepted = cur.fetchone()["count"]

            cur.close()

            stages = [
                {"stage": "Detected", "count": detected},
                {"stage": "Actioned", "count": actioned},
                {"stage": "Nudge Created", "count": nudge_total},
                {"stage": "Sent", "count": sent},
                {"stage": "Delivered", "count": delivered},
                {"stage": "Accepted", "count": accepted},
            ]

            # Add percentages
            for i, stage in enumerate(stages):
                if i == 0:
                    stage["percentage"] = 100.0
                else:
                    prev = stages[0]["count"]
                    stage["percentage"] = round((stage["count"] / max(prev, 1)) * 100, 1)

            return stages
        finally:
            if own_conn:
                conn.close()


# Singleton
analytics_service = AnalyticsService()
