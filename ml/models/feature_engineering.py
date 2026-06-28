"""
LifeSync — Feature Engineering
Computes ~30 features from transaction history for life event detection.
"""

import uuid
import json
from datetime import date, timedelta
from typing import Optional
from decimal import Decimal

import psycopg2
import psycopg2.extras
import pandas as pd
import numpy as np


class FeatureEngineer:
    """Computes customer features from transaction history for ML model input."""

    def __init__(self, db_config: Optional[dict] = None):
        self.db_config = db_config or {
            "host": "localhost",
            "port": 5432,
            "dbname": "lifesync",
            "user": "lifesync",
            "password": "lifesync123",
        }

    def _get_conn(self):
        return psycopg2.connect(**self.db_config)

    def compute_features(self, customer_id: str, conn=None) -> dict:
        """Compute all features for a single customer from last 180 days of transactions."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        today = date.today()

        # Fetch transactions from last 180 days
        cur.execute("""
            SELECT amount, transaction_type, category, merchant_name,
                   channel, balance_after, transaction_date
            FROM transactions
            WHERE customer_id = %s
              AND transaction_date >= %s
            ORDER BY transaction_date DESC
        """, (customer_id, today - timedelta(days=180)))

        txns = cur.fetchall()

        # Convert to easier format
        transactions = []
        for t in txns:
            transactions.append({
                "amount": float(t["amount"]) if t["amount"] else 0,
                "type": t["transaction_type"],
                "category": t["category"],
                "merchant": t["merchant_name"] or "",
                "channel": t["channel"],
                "balance": float(t["balance_after"]) if t["balance_after"] else 0,
                "date": t["transaction_date"].date() if hasattr(t["transaction_date"], 'date') else t["transaction_date"],
            })

        # Fetch customer profile
        cur.execute("""
            SELECT segment, yono_active, whatsapp_opted_in, date_of_birth
            FROM customers WHERE id = %s
        """, (customer_id,))
        profile = cur.fetchone()

        features = {}

        # ---- SALARY FEATURES ----
        salary_txns = [t for t in transactions if t["category"] == "SALARY" and t["type"] == "CREDIT"]
        salary_30d = [t for t in salary_txns if (today - t["date"]).days <= 30]
        salary_90d = [t for t in salary_txns if (today - t["date"]).days <= 90]

        features["salary_active"] = len(salary_30d) > 0 and sum(t["amount"] for t in salary_30d) >= 15000
        features["last_salary_amount"] = salary_txns[0]["amount"] if salary_txns else 0.0
        features["salary_gap_days"] = (today - salary_txns[0]["date"]).days if salary_txns else 180

        if len(salary_90d) >= 3:
            amounts = [t["amount"] for t in salary_90d]
            features["salary_trend"] = round((amounts[0] - amounts[-1]) / max(amounts[-1], 1) * 100, 2)
        else:
            features["salary_trend"] = 0.0

        # ---- MEDICAL FEATURES ----
        medical_txns = [t for t in transactions if t["category"] == "MEDICAL"]
        med_7d = [t for t in medical_txns if (today - t["date"]).days <= 7]
        med_30d = [t for t in medical_txns if (today - t["date"]).days <= 30]
        med_90d = [t for t in medical_txns if (today - t["date"]).days <= 90]

        features["medical_spend_7d"] = round(sum(t["amount"] for t in med_7d), 2)
        features["medical_spend_30d"] = round(sum(t["amount"] for t in med_30d), 2)
        features["medical_spend_90d"] = round(sum(t["amount"] for t in med_90d), 2)
        features["medical_transaction_count_30d"] = len(med_30d)

        avg_90d_monthly = features["medical_spend_90d"] / 3 if features["medical_spend_90d"] > 0 else 1
        features["medical_spike_detected"] = features["medical_spend_30d"] > 3 * avg_90d_monthly and features["medical_spend_30d"] > 5000

        hospital_visits = [t for t in med_30d if t["amount"] > 5000 and
                          any(h in t["merchant"].lower() for h in ["hospital", "healthcare", "fortis", "apollo", "max", "aiims", "cloudnine"])]
        features["hospital_visits_30d"] = len(hospital_visits)

        # ---- EDUCATION FEATURES ----
        edu_txns = [t for t in transactions if t["category"] == "EDUCATION"]
        edu_30d = [t for t in edu_txns if (today - t["date"]).days <= 30]
        edu_90d = [t for t in edu_txns if (today - t["date"]).days <= 90]
        edu_60d = [t for t in edu_txns if (today - t["date"]).days <= 60]

        features["education_spend_30d"] = round(sum(t["amount"] for t in edu_30d), 2)
        features["education_spend_90d"] = round(sum(t["amount"] for t in edu_90d), 2)

        # New education payee in last 60 days
        edu_merchants_old = set(t["merchant"] for t in edu_txns if (today - t["date"]).days > 60)
        edu_merchants_new = set(t["merchant"] for t in edu_60d)
        features["new_education_payee"] = len(edu_merchants_new - edu_merchants_old) > 0

        # Recurring education fee pattern
        edu_amounts_30d = [t["amount"] for t in edu_30d if 3000 <= t["amount"] <= 50000]
        features["education_fee_pattern"] = len(edu_amounts_30d) > 0

        # ---- JEWELLERY & MARRIAGE SIGNALS ----
        jewel_txns = [t for t in transactions if t["category"] == "JEWELLERY"]
        jewel_90d = [t for t in jewel_txns if (today - t["date"]).days <= 90]

        features["jewellery_spend_90d"] = round(sum(t["amount"] for t in jewel_90d), 2)
        features["jewellery_transaction_count"] = len(jewel_90d)
        features["large_jewellery_purchase"] = any(t["amount"] > 50000 for t in jewel_90d)

        # Joint payee detection
        other_txns_60d = [t for t in transactions if t["category"] == "OTHER" and (today - t["date"]).days <= 60]
        joint_keywords = ["joint", "spouse", "wife", "husband"]
        features["new_joint_payee_detected"] = any(
            any(kw in t["merchant"].lower() for kw in joint_keywords) for t in other_txns_60d
        )

        # Hotel/travel spike
        travel_30d = [t for t in transactions if t["category"] == "TRAVEL" and (today - t["date"]).days <= 30]
        travel_90d = [t for t in transactions if t["category"] == "TRAVEL" and (today - t["date"]).days <= 90]
        travel_spend_30d = sum(t["amount"] for t in travel_30d)
        travel_spend_90d_avg = sum(t["amount"] for t in travel_90d) / 3 if travel_90d else 1
        features["hotel_travel_spike"] = travel_spend_30d > 2 * travel_spend_90d_avg and travel_spend_30d > 10000

        # ---- HOME PURCHASE SIGNALS ----
        rent_txns = [t for t in transactions if t["category"] == "RENT"]
        rent_old = [t for t in rent_txns if (today - t["date"]).days > 45]
        rent_recent = [t for t in rent_txns if (today - t["date"]).days <= 45]
        features["rental_payment_stopped"] = len(rent_old) > 0 and len(rent_recent) == 0

        # Large real estate transfer
        large_transfers = [t for t in transactions if t["amount"] > 500000 and t["type"] == "DEBIT" and
                          any(kw in t["merchant"].lower() for kw in ["builder", "propert", "registry", "dlf", "godrej", "prestige"])]
        features["large_real_estate_transfer"] = len(large_transfers) > 0

        # New EMI detection
        emi_txns = [t for t in transactions if t["category"] == "EMI"]
        emi_old = set(t["merchant"] for t in emi_txns if (today - t["date"]).days > 90)
        emi_new = set(t["merchant"] for t in emi_txns if (today - t["date"]).days <= 90)
        features["new_emi_detected"] = len(emi_new - emi_old) > 0

        # Utility new connection
        util_txns = [t for t in transactions if t["category"] == "UTILITIES" and (today - t["date"]).days <= 60]
        features["utility_new_connection"] = any("new connection" in t["merchant"].lower() for t in util_txns)

        # ---- INCOME SIGNALS ----
        credit_txns = [t for t in transactions if t["type"] == "CREDIT"]
        income_by_month = {}
        for t in credit_txns:
            key = (t["date"].year, t["date"].month)
            income_by_month[key] = income_by_month.get(key, 0) + t["amount"]

        sorted_months = sorted(income_by_month.keys(), reverse=True)
        if len(sorted_months) >= 3:
            last_month_income = income_by_month.get(sorted_months[0], 0)
            avg_3m = sum(income_by_month.get(m, 0) for m in sorted_months[:3]) / 3
            features["avg_monthly_income_3m"] = round(avg_3m, 2)
            features["income_spike"] = last_month_income > 1.5 * avg_3m if avg_3m > 0 else False
            features["income_drop"] = last_month_income < 0.5 * avg_3m if avg_3m > 0 else False
        else:
            features["avg_monthly_income_3m"] = 0.0
            features["income_spike"] = False
            features["income_drop"] = False

        # ---- DIGITAL BEHAVIOUR ----
        upi_30d = [t for t in transactions if t["channel"] == "UPI" and (today - t["date"]).days <= 30]
        features["upi_frequency_30d"] = len(upi_30d)
        features["yono_sessions_30d"] = profile["yono_active"] and len(upi_30d) * 2 or 0  # Proxy
        features["first_yono_login_30d"] = False  # Would need separate data source

        upi_60d = [t for t in transactions if t["channel"] == "UPI" and 30 < (today - t["date"]).days <= 60]
        if len(upi_60d) > 0:
            features["upi_adoption_trend"] = round((len(upi_30d) - len(upi_60d)) / max(len(upi_60d), 1) * 100, 2)
        else:
            features["upi_adoption_trend"] = 0.0

        # ---- EMI STRESS ----
        emi_30d = [t for t in transactions if t["category"] == "EMI" and (today - t["date"]).days <= 30]
        features["emi_count"] = len(emi_30d)
        features["emi_total_monthly"] = round(sum(t["amount"] for t in emi_30d), 2)

        monthly_income = features.get("avg_monthly_income_3m", 1)
        features["emi_to_income_ratio"] = round(
            features["emi_total_monthly"] / max(monthly_income, 1), 4
        )
        features["emi_missed_30d"] = False  # Would need expected vs actual comparison

        # ---- AGGREGATE FEATURES ----
        debit_30d = [t for t in transactions if t["type"] == "DEBIT" and (today - t["date"]).days <= 30]
        features["avg_monthly_spend"] = round(sum(t["amount"] for t in debit_30d), 2)

        if own_conn:
            conn.close()

        # Convert booleans to int for ML
        features_ml = {}
        for k, v in features.items():
            if isinstance(v, bool):
                features_ml[k] = int(v)
            elif isinstance(v, (int, float)):
                features_ml[k] = float(v)
            else:
                features_ml[k] = v

        cur.close()
        return features_ml

    def batch_compute_all(self, conn=None) -> pd.DataFrame:
        """Compute features for all customers and update customer_features table."""
        own_conn = conn is None
        if own_conn:
            conn = self._get_conn()

        cur = conn.cursor()
        cur.execute("SELECT id FROM customers")
        customer_ids = [row[0] for row in cur.fetchall()]

        all_features = []
        print(f"Computing features for {len(customer_ids)} customers...")

        for i, cid in enumerate(customer_ids):
            try:
                features = self.compute_features(str(cid), conn)
                features["customer_id"] = str(cid)
                all_features.append(features)

                # Upsert into customer_features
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
                    str(uuid.uuid4()), str(cid), json.dumps(features),
                    bool(features.get("salary_active", False)),
                    features.get("avg_monthly_spend", 0),
                    features.get("medical_spend_30d", 0),
                    features.get("education_spend_30d", 0),
                    features.get("jewellery_spend_90d", 0),
                    features.get("emi_count", 0),
                    features.get("emi_total_monthly", 0),
                    features.get("salary_gap_days", 0),
                    features.get("upi_frequency_30d", 0),
                ))

                if (i + 1) % 50 == 0:
                    conn.commit()
                    print(f"  ... computed {i + 1}/{len(customer_ids)}")
            except Exception as e:
                import traceback
                print(f"  ⚠ Error computing features for {cid}: {e}")
                traceback.print_exc()
                conn.rollback()
                continue

        conn.commit()
        cur.close()

        if own_conn:
            conn.close()

        df = pd.DataFrame(all_features)
        print(f"✓ Features computed for {len(df)} customers")
        return df


if __name__ == "__main__":
    engineer = FeatureEngineer()
    df = engineer.batch_compute_all()
    print(f"\nFeature DataFrame shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
