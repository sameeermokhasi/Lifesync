"""
LifeSync — Eligibility Agent
Node 1: Checks customer eligibility for proactive engagement.
"""

import time
from agents.state import AgentState


def eligibility_check(state: AgentState) -> AgentState:
    """Check if customer is eligible for proactive engagement."""
    start = time.time()

    profile = state.get("customer_profile", {})
    event = state.get("life_event", {})
    trace = state.get("execution_trace", [])

    eligible = True
    reasons = []
    eligible_products = []

    # Check account status (KYC)
    kyc = profile.get("kyc_status", "PENDING")
    if kyc != "COMPLETE":
        reasons.append(f"KYC status is {kyc}, not COMPLETE")

    # Check opt-out status
    if profile.get("opted_out_proactive", False):
        eligible = False
        reasons.append("Customer has opted out of proactive communications")

    # CIBIL score proxy from features (emi_to_income_ratio)
    features = state.get("feature_explanation", {})
    emi_ratio = features.get("emi_to_income_ratio", 0)
    cibil_proxy = max(300, 900 - int(emi_ratio * 500))

    event_type = event.get("event_type", "")

    # Determine eligible products based on event type
    product_map = {
        "MARRIAGE": ["SBI Home Loan", "SBI Life Smart Humsafar", "SBI Savings Plus Account"],
        "NEW_CHILD": ["SBI Life Smart Scholar", "SBI Sukanya Samriddhi", "SBI Child Education Loan"],
        "JOB_LOSS": ["SBI Salary Advance", "SBI Personal Loan", "SBI Overdraft against FD"],
        "HOME_PURCHASE": ["SBI Home Loan MaxGain", "SBI Home Top-up Loan", "SBI Rinn Raksha"],
        "EDUCATION_START": ["SBI Scholar Loan", "SBI Education Loan", "SBI Student Education Plan"],
        "MEDICAL_CRISIS": ["SBI Personal Loan", "SBI Health Insurance", "SBI Overdraft"],
        "INCOME_SPIKE": ["SBI Wealth FD", "SBI Mutual Fund SIP", "SBI Gold Loan"],
        "RETIREMENT_APPROACHING": ["SBI Annuity Plan", "SBI Senior Citizen FD", "SBI Pension Scheme"],
        "DIGITAL_ADOPTION": ["YONO Premium", "SBI Credit Card", "SBI Savings Account Upgrade"],
        "TRAVEL_PATTERN": ["SBI Travel Card", "SBI Credit Card", "SBI Travel Insurance"],
    }

    eligible_products = product_map.get(event_type, ["SBI Savings Plus"])

    # For loan products, check CIBIL
    if cibil_proxy < 650:
        loan_products = [p for p in eligible_products if "Loan" in p or "Advance" in p or "Overdraft" in p]
        if loan_products:
            eligible_products = [p for p in eligible_products if p not in loan_products]
            reasons.append(f"CIBIL proxy {cibil_proxy} < 650, loan products excluded")

    if not eligible_products:
        eligible = False
        reasons.append("No eligible products remaining after checks")

    if not reasons:
        reasons.append("All eligibility checks passed")

    duration = int((time.time() - start) * 1000)

    result = {
        "eligible": eligible,
        "reason": "; ".join(reasons),
        "eligible_products": eligible_products,
        "cibil_proxy": cibil_proxy,
    }

    trace.append({
        "node": "eligibility_check",
        "duration_ms": duration,
        "status": "PASSED" if eligible else "BLOCKED",
        "input_summary": f"Customer {profile.get('name', 'N/A')}, Event: {event_type}",
        "output_summary": f"Eligible: {eligible}, Products: {len(eligible_products)}",
        "details": result,
    })

    return {
        **state,
        "eligibility_result": result,
        "execution_trace": trace,
    }
