"""
LifeSync — Compliance Agent
Node 3: Applies regulatory and business rules to filter recommendations.
"""

import time
from datetime import datetime
from agents.state import AgentState


# Mock DND registry
DND_NUMBERS = {"+919000000001", "+919000000002", "+919000000003"}


def compliance_check(state: AgentState) -> AgentState:
    """Apply compliance rules to recommended products."""
    start = time.time()

    profile = state.get("customer_profile", {})
    products = state.get("recommended_products", [])
    features = state.get("feature_explanation", {})
    trace = state.get("execution_trace", [])

    approved_products = []
    rejection_reasons = []

    # Rule 1: EMI-to-income ratio check
    emi_ratio = features.get("emi_to_income_ratio", 0)
    if emi_ratio > 0.65:
        credit_blocked = [p for p in products if p["category"] in ["LOAN", "CARD"]]
        products = [p for p in products if p not in credit_blocked]
        if credit_blocked:
            rejection_reasons.append(f"EMI-to-income ratio {emi_ratio:.2f} > 0.65, credit products blocked")

    # Rule 2: Age restrictions for insurance
    dob = profile.get("date_of_birth")
    if dob:
        if isinstance(dob, str):
            try:
                dob = datetime.strptime(dob, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                dob = None

        if dob:
            age = (datetime.now().date() - dob).days // 365
            if age < 18 or age > 70:
                insurance_blocked = [p for p in products if p["category"] == "INSURANCE"]
                products = [p for p in products if p not in insurance_blocked]
                if insurance_blocked:
                    rejection_reasons.append(f"Customer age {age}, insurance products restricted")

    # Rule 3: Time-of-day check (9PM-8AM IST)
    now_ist = datetime.now()  # Simplified — assumes IST
    hour = now_ist.hour
    if hour >= 21 or hour < 8:
        rejection_reasons.append("Outside allowed contact hours (8AM-9PM IST)")
        # Don't block, just note — the nudge will be queued

    # Rule 4: DND registry
    phone = profile.get("phone", "")
    if phone in DND_NUMBERS:
        rejection_reasons.append("Customer phone on DND registry, SMS/call blocked")

    # Rule 5: KYC check for investment products
    kyc = profile.get("kyc_status", "PENDING")
    if kyc != "COMPLETE":
        inv_blocked = [p for p in products if p["category"] == "INVESTMENT"]
        products = [p for p in products if p not in inv_blocked]
        if inv_blocked:
            rejection_reasons.append("KYC incomplete, investment products blocked")

    approved_products = products
    approved = len(approved_products) > 0

    if not rejection_reasons:
        rejection_reasons.append("All compliance checks passed")

    duration = int((time.time() - start) * 1000)

    result = {
        "approved": approved,
        "approved_products": approved_products,
        "rejection_reasons": rejection_reasons,
    }

    trace.append({
        "node": "compliance_check",
        "duration_ms": duration,
        "status": "APPROVED" if approved else "BLOCKED",
        "input_summary": f"{len(state.get('recommended_products', []))} products to check",
        "output_summary": f"Approved: {len(approved_products)}, Rejections: {len([r for r in rejection_reasons if 'passed' not in r])}",
        "details": result,
    })

    return {
        **state,
        "compliance_check": result,
        "execution_trace": trace,
    }
