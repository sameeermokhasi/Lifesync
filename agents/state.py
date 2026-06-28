"""
LifeSync — Agent State Definition
"""

from typing import TypedDict, Optional


class AgentState(TypedDict, total=False):
    customer_id: str
    customer_profile: dict
    life_event: dict
    feature_explanation: dict
    eligibility_result: dict
    recommended_products: list
    compliance_check: dict
    personalised_message: dict
    selected_channel: dict
    final_nudge: dict
    error: Optional[str]
    execution_trace: list
