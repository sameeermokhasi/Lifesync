"""
LifeSync — Event Detector Service
Wraps ML classifier for use in the API. Handles feature computation + prediction + dedup.
"""

import uuid
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Optional

import psycopg2
import psycopg2.extras

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from ml.models.feature_engineering import FeatureEngineer
from ml.models.life_event_classifier import MultiLabelLifeEventClassifier


class EventDetector:
    """Detects life events from customer transaction patterns."""

    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.classifier = MultiLabelLifeEventClassifier()
        self._models_loaded = False

    def _ensure_models_loaded(self):
        if not self._models_loaded:
            try:
                self._models_loaded = self.classifier.load_models()
            except Exception as e:
                print(f"⚠ Could not load ML models: {e}")

    def detect_events(self, customer_id: str, conn=None) -> list:
        """
        Run the full detection pipeline for a customer.
        Returns list of detected events (above threshold).
        """
        self._ensure_models_loaded()

        own_conn = conn is None
        if own_conn:
            conn = self.feature_engineer._get_conn()

        try:
            # Step 1: Compute features
            features = self.feature_engineer.compute_features(customer_id, conn)

            if not self._models_loaded:
                return []

            # Step 2: Run classifier
            predictions = self.classifier.predict(features)

            # Step 3: Filter for threshold-met predictions
            detected = [p for p in predictions if p.threshold_met]

            # Step 4: Dedup — check if same event already actioned in last 90 days
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            deduped_events = []

            for pred in detected:
                cur.execute("""
                    SELECT id FROM life_events
                    WHERE customer_id = %s
                      AND event_type = %s
                      AND status IN ('DETECTED', 'ACTIONED')
                      AND detected_at > %s
                """, (customer_id, pred.event_type, datetime.now() - timedelta(days=90)))

                existing = cur.fetchone()
                if not existing:
                    # Create new life event
                    event_id = str(uuid.uuid4())
                    explanation = self.classifier.explain(features, pred.event_type)

                    cur.execute("""
                        INSERT INTO life_events (id, customer_id, event_type, confidence_score,
                            detected_at, supporting_signals, status, model_version)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        event_id, customer_id, pred.event_type,
                        pred.confidence, datetime.now(),
                        json.dumps(explanation.get("feature_contributions", [])[:5]),
                        "DETECTED", "v1.0"
                    ))

                    deduped_events.append({
                        "id": event_id,
                        "event_type": pred.event_type,
                        "confidence": pred.confidence,
                        "top_features": pred.top_features,
                        "explanation": explanation,
                    })

            conn.commit()
            cur.close()

            # Step 5: Update customer features table
            self._update_features_table(customer_id, features, conn)

            return deduped_events

        except Exception as e:
            print(f"⚠ Detection error for {customer_id}: {e}")
            import traceback
            traceback.print_exc()
            return []
        finally:
            if own_conn:
                conn.close()

    def _update_features_table(self, customer_id: str, features: dict, conn):
        """Update or insert customer features."""
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO customer_features (id, customer_id, feature_vector,
                    salary_active, avg_monthly_spend, medical_spend_30d,
                    education_spend_30d, jewellery_spend_30d, emi_count,
                    emi_total_monthly, salary_gap_days, upi_frequency_30d,
                    updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (customer_id) DO UPDATE SET
                    feature_vector = EXCLUDED.feature_vector,
                    salary_active = EXCLUDED.salary_active,
                    avg_monthly_spend = EXCLUDED.avg_monthly_spend,
                    medical_spend_30d = EXCLUDED.medical_spend_30d,
                    education_spend_30d = EXCLUDED.education_spend_30d,
                    jewellery_spend_30d = EXCLUDED.jewellery_spend_30d,
                    emi_count = EXCLUDED.emi_count,
                    emi_total_monthly = EXCLUDED.emi_total_monthly,
                    salary_gap_days = EXCLUDED.salary_gap_days,
                    upi_frequency_30d = EXCLUDED.upi_frequency_30d,
                    updated_at = NOW()
            """, (
                str(uuid.uuid4()), customer_id, json.dumps(features),
                features.get("salary_active", 0),
                features.get("avg_monthly_spend", 0),
                features.get("medical_spend_30d", 0),
                features.get("education_spend_30d", 0),
                features.get("jewellery_spend_90d", 0),
                features.get("emi_count", 0),
                features.get("emi_total_monthly", 0),
                features.get("salary_gap_days", 0),
                features.get("upi_frequency_30d", 0),
            ))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"⚠ Error updating features for {customer_id}: {e}")
        finally:
            cur.close()

    def get_explanation(self, customer_id: str, event_type: str, conn=None) -> dict:
        """Get SHAP explanation for a specific event type."""
        self._ensure_models_loaded()
        own_conn = conn is None
        if own_conn:
            conn = self.feature_engineer._get_conn()
        try:
            features = self.feature_engineer.compute_features(customer_id, conn)
            return self.classifier.explain(features, event_type)
        finally:
            if own_conn:
                conn.close()


# Singleton instance
event_detector = EventDetector()
