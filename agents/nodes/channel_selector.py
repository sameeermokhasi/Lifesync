"""
LifeSync — Channel Selector Agent
Node 5: Selects optimal delivery channel based on customer profile and event urgency.
"""

import time
from agents.state import AgentState


# Event urgency mapping
EVENT_URGENCY = {
    "MEDICAL_CRISIS": "HIGH",
    "JOB_LOSS": "HIGH",
    "HOME_PURCHASE": "MEDIUM",
    "MARRIAGE": "MEDIUM",
    "NEW_CHILD": "MEDIUM",
    "EDUCATION_START": "LOW",
    "INCOME_SPIKE": "LOW",
    "RETIREMENT_APPROACHING": "LOW",
    "DIGITAL_ADOPTION": "LOW",
    "TRAVEL_PATTERN": "LOW",
}


def channel_selection(state: AgentState) -> AgentState:
    """Select the optimal delivery channel."""
    start = time.time()

    profile = state.get("customer_profile", {})
    event = state.get("life_event", {})
    compliance = state.get("compliance_check", {})
    message = state.get("personalised_message", {})
    trace = state.get("execution_trace", [])

    whatsapp_opted_in = profile.get("whatsapp_opted_in", False)
    yono_active = profile.get("yono_active", False)
    segment = profile.get("segment", "MASS")
    event_type = event.get("event_type", "")
    urgency = EVENT_URGENCY.get(event_type, "LOW")

    # Get digital activity from features
    features = state.get("feature_explanation", {})
    yono_sessions = features.get("yono_sessions_30d", 0)

    primary_channel = "SMS"  # Default
    secondary_channel = None
    rm_callback_required = False

    # Priority logic
    if whatsapp_opted_in and yono_sessions > 5:
        primary_channel = "WHATSAPP"
        secondary_channel = "YONO"
    elif yono_active:
        primary_channel = "YONO"
        secondary_channel = "SMS" if whatsapp_opted_in else None
    elif whatsapp_opted_in:
        primary_channel = "WHATSAPP"
    else:
        primary_channel = "SMS"

    # HNI special handling
    if segment == "HNI" and event_type in ["MEDICAL_CRISIS", "JOB_LOSS"]:
        rm_callback_required = True

    # Select appropriate message version
    channel_message_map = {
        "WHATSAPP": message.get("whatsapp_message", message.get("full_message", "")),
        "SMS": message.get("sms_message", message.get("full_message", "")),
        "YONO": message.get("full_message", ""),
        "EMAIL": message.get("full_message", ""),
    }

    products = compliance.get("approved_products", [])
    product_name = products[0]["product"] if products else "SBI Product"

    final_nudge = {
        "product_recommended": product_name,
        "message_text": channel_message_map.get(primary_channel, message.get("full_message", "")),
        "channel": primary_channel,
        "all_messages": message,
    }

    duration = int((time.time() - start) * 1000)

    result = {
        "primary_channel": primary_channel,
        "secondary_channel": secondary_channel,
        "rm_callback_required": rm_callback_required,
        "urgency": urgency,
    }

    trace.append({
        "node": "channel_selection",
        "duration_ms": duration,
        "status": "COMPLETED",
        "input_summary": f"WhatsApp: {whatsapp_opted_in}, YONO: {yono_active}, Segment: {segment}",
        "output_summary": f"Channel: {primary_channel}" + (f" + {secondary_channel}" if secondary_channel else "") + (f" + RM Callback" if rm_callback_required else ""),
        "details": result,
    })

    return {
        **state,
        "selected_channel": result,
        "final_nudge": final_nudge,
        "execution_trace": trace,
    }
