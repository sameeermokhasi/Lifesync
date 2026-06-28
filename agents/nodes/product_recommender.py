"""
LifeSync — Product Recommender Agent
Node 2: Ranks and recommends products based on event type and customer profile.
"""

import time
from agents.state import AgentState


# Product details with descriptions and segment weights
PRODUCT_DETAILS = {
    "SBI Home Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.6, "PREMIUM": 0.9, "HNI": 0.7}},
    "SBI Home Loan MaxGain": {"category": "LOAN", "segment_weights": {"MASS": 0.4, "PREMIUM": 0.8, "HNI": 0.95}},
    "SBI Home Top-up Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.5, "PREMIUM": 0.7, "HNI": 0.6}},
    "SBI Life Smart Humsafar": {"category": "INSURANCE", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.6}},
    "SBI Life Smart Scholar": {"category": "INSURANCE", "segment_weights": {"MASS": 0.8, "PREMIUM": 0.7, "HNI": 0.5}},
    "SBI Sukanya Samriddhi": {"category": "SAVINGS", "segment_weights": {"MASS": 0.9, "PREMIUM": 0.7, "HNI": 0.5}},
    "SBI Child Education Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.4}},
    "SBI Savings Plus Account": {"category": "SAVINGS", "segment_weights": {"MASS": 0.8, "PREMIUM": 0.5, "HNI": 0.3}},
    "SBI Salary Advance": {"category": "LOAN", "segment_weights": {"MASS": 0.9, "PREMIUM": 0.6, "HNI": 0.2}},
    "SBI Personal Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.5}},
    "SBI Overdraft against FD": {"category": "LOAN", "segment_weights": {"MASS": 0.4, "PREMIUM": 0.7, "HNI": 0.9}},
    "SBI Rinn Raksha": {"category": "INSURANCE", "segment_weights": {"MASS": 0.6, "PREMIUM": 0.8, "HNI": 0.7}},
    "SBI Scholar Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.8, "PREMIUM": 0.7, "HNI": 0.4}},
    "SBI Education Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.5}},
    "SBI Student Education Plan": {"category": "INSURANCE", "segment_weights": {"MASS": 0.6, "PREMIUM": 0.7, "HNI": 0.5}},
    "SBI Health Insurance": {"category": "INSURANCE", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.6}},
    "SBI Overdraft": {"category": "LOAN", "segment_weights": {"MASS": 0.5, "PREMIUM": 0.7, "HNI": 0.8}},
    "SBI Wealth FD": {"category": "SAVINGS", "segment_weights": {"MASS": 0.3, "PREMIUM": 0.6, "HNI": 0.95}},
    "SBI Mutual Fund SIP": {"category": "INVESTMENT", "segment_weights": {"MASS": 0.5, "PREMIUM": 0.8, "HNI": 0.9}},
    "SBI Gold Loan": {"category": "LOAN", "segment_weights": {"MASS": 0.6, "PREMIUM": 0.5, "HNI": 0.3}},
    "YONO Premium": {"category": "DIGITAL", "segment_weights": {"MASS": 0.4, "PREMIUM": 0.7, "HNI": 0.9}},
    "SBI Credit Card": {"category": "CARD", "segment_weights": {"MASS": 0.6, "PREMIUM": 0.8, "HNI": 0.7}},
    "SBI Savings Account Upgrade": {"category": "SAVINGS", "segment_weights": {"MASS": 0.8, "PREMIUM": 0.5, "HNI": 0.2}},
    "SBI Annuity Plan": {"category": "INSURANCE", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.9}},
    "SBI Senior Citizen FD": {"category": "SAVINGS", "segment_weights": {"MASS": 0.8, "PREMIUM": 0.7, "HNI": 0.6}},
    "SBI Pension Scheme": {"category": "INSURANCE", "segment_weights": {"MASS": 0.7, "PREMIUM": 0.8, "HNI": 0.5}},
    "SBI Travel Card": {"category": "CARD", "segment_weights": {"MASS": 0.5, "PREMIUM": 0.7, "HNI": 0.9}},
    "SBI Travel Insurance": {"category": "INSURANCE", "segment_weights": {"MASS": 0.5, "PREMIUM": 0.7, "HNI": 0.8}},
}


def product_recommendation(state: AgentState) -> AgentState:
    """Score and recommend top 2 products for the customer."""
    start = time.time()

    profile = state.get("customer_profile", {})
    event = state.get("life_event", {})
    eligibility = state.get("eligibility_result", {})
    trace = state.get("execution_trace", [])

    eligible_products = eligibility.get("eligible_products", [])
    segment = profile.get("segment", "MASS")
    confidence = event.get("confidence_score", 0.5)

    scored_products = []
    for product_name in eligible_products:
        details = PRODUCT_DETAILS.get(product_name, {})
        segment_weight = details.get("segment_weights", {}).get(segment, 0.5)

        # Score = segment_weight * 0.5 + confidence * 0.3 + base * 0.2
        score = segment_weight * 0.5 + confidence * 0.3 + 0.7 * 0.2

        rationale = f"Score {score:.2f}: segment fit ({segment_weight:.1f}), event confidence ({confidence:.2f})"

        scored_products.append({
            "product": product_name,
            "category": details.get("category", "OTHER"),
            "score": round(score, 3),
            "rationale": rationale,
        })

    # Sort by score and take top 2
    scored_products.sort(key=lambda x: x["score"], reverse=True)
    top_2 = scored_products[:2]

    duration = int((time.time() - start) * 1000)

    trace.append({
        "node": "product_recommendation",
        "duration_ms": duration,
        "status": "COMPLETED",
        "input_summary": f"Segment: {segment}, Event confidence: {confidence:.2f}, {len(eligible_products)} eligible products",
        "output_summary": f"Top recommendations: {', '.join(p['product'] for p in top_2)}",
        "details": {"scored_products": scored_products, "selected": top_2},
    })

    return {
        **state,
        "recommended_products": top_2,
        "execution_trace": trace,
    }
