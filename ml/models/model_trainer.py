"""
LifeSync — Model Trainer
Entry point to train all life event classifiers from synthetic data.
Run: python -m ml.models.model_trainer
"""

import json
import uuid
from datetime import datetime

import pandas as pd
import psycopg2
import psycopg2.extras

from ml.models.feature_engineering import FeatureEngineer
from ml.models.life_event_classifier import MultiLabelLifeEventClassifier, EVENT_TYPES

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "lifesync",
    "user": "lifesync",
    "password": "lifesync123",
}


def build_labels(conn) -> pd.DataFrame:
    """Build label DataFrame from life_events table."""
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # Get all customers
    cur.execute("SELECT id FROM customers")
    customer_ids = [str(row["id"]) for row in cur.fetchall()]

    # Get life events
    cur.execute("SELECT customer_id, event_type FROM life_events")
    events = cur.fetchall()

    # Build label matrix
    labels = {cid: {et: 0 for et in EVENT_TYPES} for cid in customer_ids}

    # Map synthetic event types to classifier event types
    event_mapping = {
        "MARRIAGE": "MARRIAGE",
        "NEW_CHILD": "NEW_CHILD",
        "JOB_LOSS": "JOB_LOSS",
        "HOME_PURCHASE": "HOME_PURCHASE",
        "EDUCATION_START": "EDUCATION_START",
    }

    for event in events:
        cid = str(event["customer_id"])
        etype = event["event_type"]
        if cid in labels and etype in labels[cid]:
            labels[cid][etype] = 1

    # Also derive implicit labels from features for event types not in synthetic data
    cur.execute("""
        SELECT customer_id, feature_vector FROM customer_features
        WHERE feature_vector IS NOT NULL
    """)
    features_rows = cur.fetchall()

    for row in features_rows:
        cid = str(row["customer_id"])
        if cid not in labels:
            continue

        fv = row["feature_vector"] if isinstance(row["feature_vector"], dict) else json.loads(row["feature_vector"] or "{}")

        # MEDICAL_CRISIS: high medical spend + hospital visits
        if fv.get("medical_spike_detected", 0) and fv.get("hospital_visits_30d", 0) >= 1:
            labels[cid]["MEDICAL_CRISIS"] = 1

        # INCOME_SPIKE
        if fv.get("income_spike", 0):
            labels[cid]["INCOME_SPIKE"] = 1

        # DIGITAL_ADOPTION: high UPI adoption trend
        if fv.get("upi_adoption_trend", 0) > 50 and fv.get("upi_frequency_30d", 0) > 20:
            labels[cid]["DIGITAL_ADOPTION"] = 1

        # TRAVEL_PATTERN: hotel/travel spike
        if fv.get("hotel_travel_spike", 0):
            labels[cid]["TRAVEL_PATTERN"] = 1

    cur.close()

    labels_df = pd.DataFrame.from_dict(labels, orient="index")
    labels_df.index.name = "customer_id"
    return labels_df


def save_metrics_to_db(conn, metrics: dict, model_version: str):
    """Save model metrics to model_metrics table."""
    cur = conn.cursor()
    for event_type, m in metrics.items():
        cur.execute("""
            INSERT INTO model_metrics (id, model_version, event_type,
                precision_score, recall_score, f1_score, training_samples, trained_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            str(uuid.uuid4()), model_version, event_type,
            float(m.get("precision", 0)),
            float(m.get("recall", 0)),
            float(m.get("f1", 0)),
            int(m.get("samples", 0)),
            datetime.now()
        ))
    conn.commit()
    cur.close()


def main():
    print("=" * 60)
    print("LifeSync — Model Training Pipeline")
    print("=" * 60)

    conn = psycopg2.connect(**DB_CONFIG)
    print("\n✓ Connected to PostgreSQL")

    # Step 1: Compute features for all customers
    print("\n--- Step 1: Feature Engineering ---")
    engineer = FeatureEngineer(DB_CONFIG)
    features_df = engineer.batch_compute_all(conn)

    # Step 2: Build labels
    print("\n--- Step 2: Building Labels ---")
    labels_df = build_labels(conn)

    # Align indices
    common_ids = features_df["customer_id"].values
    labels_df = labels_df.loc[labels_df.index.isin(common_ids)]
    features_df = features_df[features_df["customer_id"].isin(labels_df.index)]
    features_df = features_df.set_index("customer_id")
    features_df = features_df.loc[labels_df.index]

    print(f"  Features shape: {features_df.shape}")
    print(f"  Labels shape: {labels_df.shape}")
    print(f"\n  Label distribution:")
    for col in labels_df.columns:
        pos = labels_df[col].sum()
        if pos > 0:
            print(f"    {col:<25} {pos} positive ({pos/len(labels_df)*100:.1f}%)")

    # Step 3: Train classifiers
    print("\n--- Step 3: Training Classifiers ---")
    classifier = MultiLabelLifeEventClassifier()
    metrics = classifier.train(features_df, labels_df)

    # Step 4: Save metrics to database
    print("\n--- Step 4: Saving Metrics ---")
    model_version = f"v1.0-{datetime.now().strftime('%Y%m%d')}"
    save_metrics_to_db(conn, metrics, model_version)
    print(f"✓ Metrics saved with version {model_version}")

    # Step 5: Test predictions on a few samples
    print("\n--- Step 5: Sample Predictions ---")
    test_ids = features_df.index[:3]
    classifier.load_models()

    for cid in test_ids:
        features = features_df.loc[cid].to_dict()
        predictions = classifier.predict(features)
        detected = [p for p in predictions if p.threshold_met]
        print(f"\n  Customer {cid[:8]}...")
        if detected:
            for p in detected:
                print(f"    → {p.event_type}: {p.confidence:.3f} ({'✓' if p.threshold_met else '✗'})")
        else:
            top = predictions[0] if predictions else None
            if top:
                print(f"    → No events above threshold (highest: {top.event_type} at {top.confidence:.3f})")

    conn.close()
    print("\n✅ Training pipeline complete!")


if __name__ == "__main__":
    main()
