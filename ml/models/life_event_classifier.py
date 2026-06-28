"""
LifeSync — Multi-Label Life Event Classifier
XGBoost-based classifier with one binary model per life event type.
"""

import os
import json
import pickle
import warnings
from typing import Optional
from dataclasses import dataclass

import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import precision_score, recall_score, f1_score

warnings.filterwarnings("ignore", category=UserWarning)

# ============================================================
# CONFIGURATION
# ============================================================

EVENT_TYPES = [
    "MARRIAGE", "NEW_CHILD", "JOB_LOSS", "HOME_PURCHASE",
    "EDUCATION_START", "RETIREMENT_APPROACHING", "MEDICAL_CRISIS",
    "INCOME_SPIKE", "DIGITAL_ADOPTION", "TRAVEL_PATTERN"
]

CONFIDENCE_THRESHOLDS = {
    "MARRIAGE": 0.72,
    "NEW_CHILD": 0.75,
    "JOB_LOSS": 0.78,
    "HOME_PURCHASE": 0.74,
    "EDUCATION_START": 0.70,
    "RETIREMENT_APPROACHING": 0.68,
    "MEDICAL_CRISIS": 0.80,
    "INCOME_SPIKE": 0.65,
    "DIGITAL_ADOPTION": 0.60,
    "TRAVEL_PATTERN": 0.65,
}

FEATURE_COLUMNS = [
    "salary_active", "last_salary_amount", "salary_gap_days", "salary_trend",
    "medical_spend_7d", "medical_spend_30d", "medical_spend_90d",
    "medical_transaction_count_30d", "medical_spike_detected", "hospital_visits_30d",
    "education_spend_30d", "education_spend_90d", "new_education_payee",
    "education_fee_pattern",
    "jewellery_spend_90d", "jewellery_transaction_count", "large_jewellery_purchase",
    "new_joint_payee_detected", "hotel_travel_spike",
    "rental_payment_stopped", "large_real_estate_transfer", "new_emi_detected",
    "utility_new_connection",
    "avg_monthly_income_3m", "income_spike", "income_drop",
    "upi_frequency_30d", "yono_sessions_30d", "upi_adoption_trend",
    "emi_count", "emi_total_monthly", "emi_to_income_ratio", "emi_missed_30d",
    "avg_monthly_spend",
]

# Human-readable feature name mapping
FEATURE_LABELS = {
    "salary_active": "Salary Active",
    "last_salary_amount": "Last Salary Amount",
    "salary_gap_days": "Days Since Last Salary",
    "salary_trend": "Salary Trend (%)",
    "medical_spend_7d": "Medical Spend (7d)",
    "medical_spend_30d": "Medical Spend (30d)",
    "medical_spend_90d": "Medical Spend (90d)",
    "medical_transaction_count_30d": "Medical Transactions (30d)",
    "medical_spike_detected": "Medical Spike Detected",
    "hospital_visits_30d": "Hospital Visits (30d)",
    "education_spend_30d": "Education Spend (30d)",
    "education_spend_90d": "Education Spend (90d)",
    "new_education_payee": "New Education Payee",
    "education_fee_pattern": "Education Fee Pattern",
    "jewellery_spend_90d": "Jewellery Spend (90d)",
    "jewellery_transaction_count": "Jewellery Transactions",
    "large_jewellery_purchase": "Large Jewellery Purchase",
    "new_joint_payee_detected": "New Joint Payee",
    "hotel_travel_spike": "Hotel/Travel Spike",
    "rental_payment_stopped": "Rental Payment Stopped",
    "large_real_estate_transfer": "Large Real Estate Transfer",
    "new_emi_detected": "New EMI Detected",
    "utility_new_connection": "New Utility Connection",
    "avg_monthly_income_3m": "Avg Monthly Income (3m)",
    "income_spike": "Income Spike",
    "income_drop": "Income Drop",
    "upi_frequency_30d": "UPI Frequency (30d)",
    "yono_sessions_30d": "YONO Sessions (30d)",
    "upi_adoption_trend": "UPI Adoption Trend",
    "emi_count": "EMI Count",
    "emi_total_monthly": "Total Monthly EMI",
    "emi_to_income_ratio": "EMI-to-Income Ratio",
    "emi_missed_30d": "EMI Missed (30d)",
    "avg_monthly_spend": "Avg Monthly Spend",
}


@dataclass
class EventPrediction:
    event_type: str
    confidence: float
    threshold_met: bool
    top_features: list

    def to_dict(self):
        return {
            "event_type": self.event_type,
            "confidence": self.confidence,
            "threshold_met": self.threshold_met,
            "top_features": self.top_features,
        }


class MultiLabelLifeEventClassifier:
    """Multi-label classifier using one XGBClassifier per life event type."""

    def __init__(self, model_dir: Optional[str] = None):
        if model_dir is None:
            model_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved")
        self.model_dir = model_dir
        self.models: dict[str, XGBClassifier] = {}
        self.feature_importances: dict[str, dict] = {}
        self.metrics: dict[str, dict] = {}
        os.makedirs(model_dir, exist_ok=True)

    def _prepare_features(self, features_df: pd.DataFrame) -> pd.DataFrame:
        """Ensure features_df has all required columns in correct order."""
        df = features_df.copy()
        for col in FEATURE_COLUMNS:
            if col not in df.columns:
                df[col] = 0
        # Convert booleans to int
        for col in df.columns:
            if df[col].dtype == bool:
                df[col] = df[col].astype(int)
        return df[FEATURE_COLUMNS].fillna(0)

    def train(self, features_df: pd.DataFrame, labels_df: pd.DataFrame) -> dict:
        """Train one XGBClassifier per event type with 5-fold stratified CV."""
        X = self._prepare_features(features_df)
        all_metrics = {}

        print(f"\nTraining {len(EVENT_TYPES)} classifiers on {len(X)} samples...")
        print(f"Feature columns: {len(FEATURE_COLUMNS)}")

        for event_type in EVENT_TYPES:
            if event_type not in labels_df.columns:
                print(f"  ⚠ No labels for {event_type}, skipping")
                continue

            y = labels_df[event_type].astype(int)
            n_positive = y.sum()
            n_negative = len(y) - n_positive

            if n_positive == 0:
                print(f"  ⚠ No positive samples for {event_type}, creating dummy model")
                # Create a model that predicts all negative
                model = XGBClassifier(n_estimators=10, use_label_encoder=False, eval_metric="logloss")
                model.fit(X, y)
                self.models[event_type] = model
                all_metrics[event_type] = {"precision": 0, "recall": 0, "f1": 0, "samples": len(y)}
                continue

            scale_pos_weight = n_negative / max(n_positive, 1)

            model = XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                scale_pos_weight=scale_pos_weight,
                use_label_encoder=False,
                eval_metric="logloss",
                random_state=42,
            )

            # 5-fold stratified cross-validation
            n_splits = min(5, n_positive) if n_positive >= 2 else 2
            skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

            fold_metrics = {"precision": [], "recall": [], "f1": []}

            for fold, (train_idx, val_idx) in enumerate(skf.split(X, y)):
                X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
                y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

                model.fit(X_train, y_train)
                y_pred = model.predict(X_val)

                fold_metrics["precision"].append(precision_score(y_val, y_pred, zero_division=0))
                fold_metrics["recall"].append(recall_score(y_val, y_pred, zero_division=0))
                fold_metrics["f1"].append(f1_score(y_val, y_pred, zero_division=0))

            # Train final model on all data
            model.fit(X, y)
            self.models[event_type] = model

            # Store feature importances
            importances = model.feature_importances_
            feat_imp = sorted(
                zip(FEATURE_COLUMNS, importances),
                key=lambda x: x[1],
                reverse=True
            )
            self.feature_importances[event_type] = [
                {"feature": f, "importance": round(float(imp), 4),
                 "label": FEATURE_LABELS.get(f, f)}
                for f, imp in feat_imp[:10]
            ]

            avg_metrics = {
                "precision": round(np.mean(fold_metrics["precision"]), 4),
                "recall": round(np.mean(fold_metrics["recall"]), 4),
                "f1": round(np.mean(fold_metrics["f1"]), 4),
                "samples": int(n_positive),
                "total": len(y),
            }
            all_metrics[event_type] = avg_metrics
            self.metrics[event_type] = avg_metrics

            print(f"  ✓ {event_type:<25} F1={avg_metrics['f1']:.3f}  "
                  f"P={avg_metrics['precision']:.3f}  R={avg_metrics['recall']:.3f}  "
                  f"(+:{n_positive}, -:{n_negative})")

        # Save models
        self._save_models()
        return all_metrics

    def predict(self, customer_features: dict) -> list[EventPrediction]:
        """Predict life events for a customer given their features."""
        if not self.models:
            self.load_models()

        # Prepare feature vector
        feature_values = [float(customer_features.get(col, 0)) for col in FEATURE_COLUMNS]
        X = pd.DataFrame([feature_values], columns=FEATURE_COLUMNS)

        predictions = []
        for event_type in EVENT_TYPES:
            if event_type not in self.models:
                continue

            model = self.models[event_type]
            proba = model.predict_proba(X)[0]

            # Probability of positive class
            confidence = float(proba[1]) if len(proba) > 1 else 0.0
            threshold = CONFIDENCE_THRESHOLDS.get(event_type, 0.75)

            # Get top features for this prediction
            top_features = self._get_top_features(model, customer_features, event_type)

            predictions.append(EventPrediction(
                event_type=event_type,
                confidence=round(confidence, 4),
                threshold_met=confidence >= threshold,
                top_features=top_features,
            ))

        # Sort by confidence descending
        predictions.sort(key=lambda p: p.confidence, reverse=True)
        return predictions

    def _get_top_features(self, model: XGBClassifier, features: dict, event_type: str) -> list:
        """Get top 5 features driving this prediction using feature importances."""
        importances = model.feature_importances_
        feature_contrib = []

        for i, col in enumerate(FEATURE_COLUMNS):
            value = float(features.get(col, 0))
            imp = float(importances[i])
            if imp > 0 and value != 0:
                feature_contrib.append({
                    "feature": col,
                    "label": FEATURE_LABELS.get(col, col),
                    "value": value,
                    "importance": round(imp, 4),
                    "direction": "positive" if value > 0 else "negative",
                })

        feature_contrib.sort(key=lambda x: x["importance"], reverse=True)
        return feature_contrib[:5]

    def explain(self, customer_features: dict, event_type: str) -> dict:
        """Detailed explanation of prediction for a specific event type."""
        if not self.models or event_type not in self.models:
            return {"error": "Model not loaded"}

        model = self.models[event_type]
        feature_values = [float(customer_features.get(col, 0)) for col in FEATURE_COLUMNS]
        X = np.array([feature_values])

        # Try SHAP, fall back to feature importances
        try:
            import shap
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X)
            base_value = float(explainer.expected_value)

            contributions = []
            for i, col in enumerate(FEATURE_COLUMNS):
                sv = float(shap_values[0][i])
                if abs(sv) > 0.001:
                    contributions.append({
                        "feature": col,
                        "label": FEATURE_LABELS.get(col, col),
                        "value": float(customer_features.get(col, 0)),
                        "shap_value": round(sv, 4),
                        "direction": "up" if sv > 0 else "down",
                    })

            contributions.sort(key=lambda x: abs(x["shap_value"]), reverse=True)

            # Generate human-readable summary
            top_up = [c for c in contributions[:5] if c["direction"] == "up"]
            summary_parts = [c["label"] for c in top_up[:3]]
            summary = f"{' and '.join(summary_parts)} are the primary signals for this detection." if summary_parts else "No strong signals detected."

            return {
                "base_value": base_value,
                "feature_contributions": contributions[:15],
                "summary": summary,
            }
        except ImportError:
            # Fallback to feature importances
            importances = model.feature_importances_
            contributions = []
            for i, col in enumerate(FEATURE_COLUMNS):
                imp = float(importances[i])
                val = float(customer_features.get(col, 0))
                if imp > 0.01:
                    contributions.append({
                        "feature": col,
                        "label": FEATURE_LABELS.get(col, col),
                        "value": val,
                        "shap_value": round(imp * (1 if val > 0 else -1), 4),
                        "direction": "up" if val > 0 else "down",
                    })

            contributions.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
            top_up = [c for c in contributions[:5] if c["direction"] == "up"]
            summary_parts = [c["label"] for c in top_up[:3]]
            summary = f"{' and '.join(summary_parts)} are the primary signals for this detection." if summary_parts else "No strong signals detected."

            return {
                "base_value": 0.5,
                "feature_contributions": contributions[:15],
                "summary": summary,
            }

    def _save_models(self):
        """Save all trained models to disk."""
        for event_type, model in self.models.items():
            path = os.path.join(self.model_dir, f"{event_type.lower()}_classifier.pkl")
            with open(path, "wb") as f:
                pickle.dump(model, f)

        # Save feature importances
        path = os.path.join(self.model_dir, "feature_importances.json")
        with open(path, "w") as f:
            json.dump(self.feature_importances, f, indent=2)

        # Save metrics
        path = os.path.join(self.model_dir, "model_metrics.json")
        with open(path, "w") as f:
            json.dump(self.metrics, f, indent=2)

        print(f"\n✓ Models saved to {self.model_dir}/")

    def load_models(self):
        """Load all trained models from disk."""
        loaded = 0
        for event_type in EVENT_TYPES:
            path = os.path.join(self.model_dir, f"{event_type.lower()}_classifier.pkl")
            if os.path.exists(path):
                with open(path, "rb") as f:
                    self.models[event_type] = pickle.load(f)
                loaded += 1

        # Load feature importances
        imp_path = os.path.join(self.model_dir, "feature_importances.json")
        if os.path.exists(imp_path):
            with open(imp_path) as f:
                self.feature_importances = json.load(f)

        # Load metrics
        metrics_path = os.path.join(self.model_dir, "model_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path) as f:
                self.metrics = json.load(f)

        print(f"✓ Loaded {loaded}/{len(EVENT_TYPES)} models")
        return loaded > 0
