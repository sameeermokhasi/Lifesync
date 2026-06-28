"""
LifeSync — FastAPI Application Entry Point
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import customers, events, nudges, analytics, websocket, demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    print("🚀 LifeSync API starting up...")

    # Try to pre-load ML models
    try:
        from app.services.event_detector import event_detector
        event_detector._ensure_models_loaded()
        print("✓ ML models loaded")
    except Exception as e:
        print(f"⚠ ML models not available: {e}")

    # Try to connect Kafka (non-blocking)
    try:
        from app.services.kafka_service import kafka_service
        status = kafka_service.health_check()
        if status["connected"]:
            print("✓ Kafka connected")
        else:
            print("⚠ Kafka not available, using direct processing")
    except Exception as e:
        print(f"⚠ Kafka init error: {e}")

    print("✅ LifeSync API ready!")
    yield

    print("👋 LifeSync API shutting down...")


app = FastAPI(
    title="LifeSync API",
    description="Agentic AI-powered proactive banking engagement platform for SBI",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(customers.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(nudges.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(demo.router, prefix="/api/v1")
app.include_router(websocket.router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    kafka_status = {"connected": False}
    try:
        from app.services.kafka_service import kafka_service
        kafka_status = kafka_service.health_check()
    except Exception:
        pass

    return {
        "status": "healthy",
        "service": "lifesync-api",
        "version": "1.0.0",
        "kafka": kafka_status,
        "pipeline_active": True,
    }


@app.get("/api/v1/model-metrics")
def get_model_metrics():
    """Get ML model metrics."""
    import psycopg2
    import psycopg2.extras

    conn = psycopg2.connect(
        host="localhost", port=5432,
        dbname="lifesync", user="lifesync", password="lifesync123"
    )
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT DISTINCT ON (event_type)
            event_type, model_version, precision_score, recall_score,
            f1_score, training_samples, trained_at
        FROM model_metrics
        ORDER BY event_type, trained_at DESC
    """)

    metrics = []
    for r in cur.fetchall():
        # Determine status
        f1 = r["f1_score"] or 0
        if f1 >= 0.7:
            status = "HEALTHY"
        elif f1 >= 0.5:
            status = "NEEDS_RETRAINING"
        else:
            status = "DEGRADED"

        metrics.append({
            "event_type": r["event_type"],
            "model_version": r["model_version"],
            "precision_score": r["precision_score"],
            "recall_score": r["recall_score"],
            "f1_score": r["f1_score"],
            "training_samples": r["training_samples"],
            "trained_at": r["trained_at"].isoformat() if r["trained_at"] else None,
            "status": status,
        })

    # Load feature importances
    import json
    feat_imp_path = "./ml/models/saved/feature_importances.json"
    feature_importances = {}
    if os.path.exists(feat_imp_path):
        with open(feat_imp_path) as f:
            feature_importances = json.load(f)

    cur.close()
    conn.close()

    return {
        "metrics": metrics,
        "feature_importances": feature_importances,
    }
