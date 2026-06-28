"""
LifeSync — Personalisation Agent
Node 4: Generates personalised messages using LLM (with template fallback).
"""

import os
import time
from agents.state import AgentState


# Message templates as LLM fallback
MESSAGE_TEMPLATES = {
    "MARRIAGE": {
        "full": "Dear {name}, congratulations on this exciting new chapter! 🎉 We noticed some wonderful preparations, and we'd love to help make your journey smoother. Our {product} is designed to support couples like you as you build your future together. With competitive rates and flexible terms, it could be the perfect partner for your new beginning. Interested? Reply YES or visit your nearest SBI branch. To opt out of future suggestions, reply STOP.",
        "sms": "Hi {name}! Congratulations! SBI {product} can help with your new journey. Visit sbi.co.in or reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 🎉\n\nCongratulations on this exciting milestone! We noticed you're preparing for something special.\n\n💍 Our *{product}* could be perfect for you:\n✅ Competitive rates\n✅ Flexible terms\n✅ Quick approval\n\nReply *YES* to learn more or visit your nearest SBI branch.\n\n_Reply STOP to opt out_",
        "push_title": "Congratulations! 🎉",
        "push_body": "SBI has a special offer for your new beginning. Tap to explore {product}.",
    },
    "NEW_CHILD": {
        "full": "Dear {name}, what a beautiful time! 👶 It looks like your family is growing, and we couldn't be happier for you. Planning for your little one's future starts early, and our {product} is designed to give your child the best head start. With tax benefits and guaranteed returns, it's the gift that keeps giving. Would you like to know more? Reply YES or visit us. To opt out, reply STOP.",
        "sms": "Hi {name}! Congrats on the new addition! SBI {product} secures your child's future. Reply YES to learn more. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 👶\n\nWhat a wonderful time for your family! It looks like there's a new member on the way.\n\n🎓 *{product}* can help secure their future:\n✅ Tax benefits\n✅ Guaranteed returns\n✅ Flexible premium\n\nReply *YES* to explore or visit your nearest branch.\n\n_Reply STOP to opt out_",
        "push_title": "For your growing family 👶",
        "push_body": "Secure your child's future with SBI {product}. Tap to explore.",
    },
    "JOB_LOSS": {
        "full": "Dear {name}, we understand that transitions can be challenging, and we're here to support you through this period. We noticed a change in your income pattern, and wanted you to know that our {product} offers quick access to funds with minimal documentation. We believe in standing by our customers during every phase of life. Let us know if we can help — reply YES or visit your branch. To opt out, reply STOP.",
        "sms": "Hi {name}, SBI is here for you. Our {product} offers quick access to funds. Visit sbi.co.in or reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*,\n\nWe understand that transitions can be challenging. We're here to support you. 🤝\n\n💰 *{product}* offers:\n✅ Quick access to funds\n✅ Minimal documentation\n✅ Flexible repayment\n\nReply *YES* to explore your options.\n\n_Reply STOP to opt out_",
        "push_title": "SBI is here for you 🤝",
        "push_body": "Quick access to funds when you need them. Tap to explore {product}.",
    },
    "HOME_PURCHASE": {
        "full": "Dear {name}, congratulations on your new home! 🏡 A home is one of the biggest milestones in life, and it looks like you're making it happen. Our {product} comes with the best interest rates in the industry, plus you can save on interest with our MaxGain feature. Ready to make it official? Reply YES or drop by your nearest branch. To opt out, reply STOP.",
        "sms": "Hi {name}! Congrats on the new home! SBI {product} has the best rates. Reply YES or visit sbi.co.in. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 🏡\n\nCongratulations on your new home! What an exciting milestone!\n\n🏠 *{product}* offers:\n✅ Lowest interest rates\n✅ Up to 30 year tenure\n✅ MaxGain savings\n\nReply *YES* to get started.\n\n_Reply STOP to opt out_",
        "push_title": "Welcome home! 🏡",
        "push_body": "SBI {product} — best rates for your dream home. Tap to explore.",
    },
    "EDUCATION_START": {
        "full": "Dear {name}, education is the best investment! 🎓 We noticed some new academic expenses, and our {product} is designed to make quality education accessible. With low interest rates and a moratorium period during studies, it ensures nothing comes between your dreams and reality. Interested? Reply YES. To opt out, reply STOP.",
        "sms": "Hi {name}! Investing in education? SBI {product} has low rates & flexible repayment. Reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 🎓\n\nEducation is the best investment! We noticed some academic planning.\n\n📚 *{product}* offers:\n✅ Low interest rates\n✅ Moratorium during studies\n✅ Cover tuition + living expenses\n\nReply *YES* to explore.\n\n_Reply STOP to opt out_",
        "push_title": "Invest in education 🎓",
        "push_body": "SBI {product} — low rates, flexible repayment. Tap to explore.",
    },
    "MEDICAL_CRISIS": {
        "full": "Dear {name}, we understand health is the top priority, and we want to make sure finances don't add to your concerns. We noticed some medical expenses, and our {product} can provide quick financial support with minimal documentation. Your wellbeing comes first — let us handle the rest. Reply YES to know more. To opt out, reply STOP.",
        "sms": "Hi {name}, health comes first. SBI {product} for quick financial support. Reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*,\n\nHealth comes first. We want to make sure finances don't add to your concerns. 🏥\n\n💊 *{product}* offers:\n✅ Quick disbursement\n✅ Minimal documentation\n✅ Flexible repayment\n\nReply *YES* to explore options.\n\n_Reply STOP to opt out_",
        "push_title": "We're here for you 🏥",
        "push_body": "Quick financial support with SBI {product}. Tap to explore.",
    },
    "INCOME_SPIKE": {
        "full": "Dear {name}, great news on the income front! 📈 It looks like things are going well, and this might be the perfect time to put your money to work. Our {product} offers excellent returns and helps you build wealth systematically. Make your money grow as fast as you do! Reply YES to learn more. To opt out, reply STOP.",
        "sms": "Hi {name}! Make your money grow with SBI {product}. Great returns & flexibility. Reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 📈\n\nGreat to see things going well! This could be a great time to grow your wealth.\n\n💰 *{product}* offers:\n✅ Excellent returns\n✅ Systematic investment\n✅ Tax benefits\n\nReply *YES* to explore.\n\n_Reply STOP to opt out_",
        "push_title": "Grow your wealth 📈",
        "push_body": "SBI {product} — make your money work harder. Tap to explore.",
    },
    "DIGITAL_ADOPTION": {
        "full": "Dear {name}, we love seeing you embrace digital banking! 📱 Since you're already enjoying the convenience, why not unlock even more with {product}? Get premium features, better rewards, and an even smoother experience. Reply YES to upgrade. To opt out, reply STOP.",
        "sms": "Hi {name}! Loving digital banking? Upgrade to SBI {product} for premium features. Reply YES. Reply STOP to opt out.",
        "whatsapp": "Hi *{name}*! 📱\n\nWe love your enthusiasm for digital banking!\n\n🚀 *{product}* unlocks:\n✅ Premium features\n✅ Better rewards\n✅ Priority support\n\nReply *YES* to upgrade.\n\n_Reply STOP to opt out_",
        "push_title": "Go premium! 📱",
        "push_body": "Unlock premium features with {product}. Tap to upgrade.",
    },
}

# Default template for any unmapped event type
DEFAULT_TEMPLATE = {
    "full": "Dear {name}, we noticed some changes in your financial patterns and wanted to share how our {product} could help you. It's designed to support customers through life's important moments. Reply YES to learn more. To opt out, reply STOP.",
    "sms": "Hi {name}! SBI {product} is designed for you. Reply YES to learn more. Reply STOP to opt out.",
    "whatsapp": "Hi *{name}*!\n\nWe have a suggestion that might help: *{product}*.\n\nReply *YES* to learn more.\n\n_Reply STOP to opt out_",
    "push_title": "A suggestion from SBI",
    "push_body": "Explore {product} — tailored for you. Tap to learn more.",
}


def _try_llm_generation(state: AgentState) -> dict | None:
    """Try to generate message via Google Gemini API. Returns None if unavailable."""
    api_key = os.environ.get("GEMINI_API_KEY", "your_key_here")
    if api_key == "your_key_here" or not api_key:
        return None

    import urllib.request
    import json

    try:
        profile = state.get("customer_profile", {})
        event = state.get("life_event", {})
        products = state.get("compliance_check", {}).get("approved_products", [])
        explanation = state.get("feature_explanation", {})

        product_name = products[0]["product"] if products else "SBI Banking Product"
        event_type = event.get("event_type", "GENERAL")
        name = profile.get("name", "Valued Customer")
        segment = profile.get("segment", "MASS")

        signals = explanation.get("feature_contributions", [])[:3] if isinstance(explanation, dict) else []
        signals_text = ", ".join([s.get("label", s.get("feature", "")) for s in signals]) if signals else "financial activity changes"

        prompt = f"""You are LifeSync, SBI's proactive banking advisor.
Write personalised, warm, professional banking messages in English.
Messages must be warm, empathetic, and under 160 words.
Do not use technical AI jargon. Use "we noticed" or "it looks like".
Always end with an easy opt-out line like "To opt out of future suggestions, reply STOP."

Customer details:
Name: {name}
Segment: {segment}
Detected Event: {event_type}
Key indicators: {signals_text}
Recommended Product: {product_name}

Generate these 5 output string properties:
1. full_message: Comprehensive, empathetic email/letter version (under 160 words).
2. sms_message: Short, action-oriented text message (under 80 characters, direct link/action).
3. whatsapp_message: Interactive message with bullet points, emojis, bold headers, and opt-out line.
4. push_title: Warm lock-screen notification title (under 40 characters).
5. push_body: Brief lock-screen notification description (under 80 characters) mentioning the product.
"""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "full_message": {"type": "STRING"},
                        "sms_message": {"type": "STRING"},
                        "whatsapp_message": {"type": "STRING"},
                        "push_title": {"type": "STRING"},
                        "push_body": {"type": "STRING"}
                    },
                    "required": ["full_message", "sms_message", "whatsapp_message", "push_title", "push_body"]
                }
            }
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        # 10 second timeout
        with urllib.request.urlopen(req, timeout=10) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            
            candidates = res_data.get("candidates", [])
            if not candidates:
                return None
            
            text_content = candidates[0]["content"]["parts"][0]["text"]
            result = json.loads(text_content)
            
            return {
                "full_message": result.get("full_message", ""),
                "sms_message": result.get("sms_message", ""),
                "whatsapp_message": result.get("whatsapp_message", ""),
                "push_title": result.get("push_title", ""),
                "push_body": result.get("push_body", ""),
                "source": "google-gemini",
            }
    except Exception as e:
        print(f"Gemini generation failed: {e}")

    return None


def message_personalisation(state: AgentState) -> AgentState:
    """Generate personalised messages for the nudge."""
    start = time.time()

    profile = state.get("customer_profile", {})
    event = state.get("life_event", {})
    compliance = state.get("compliance_check", {})
    trace = state.get("execution_trace", [])

    products = compliance.get("approved_products", [])
    product_name = products[0]["product"] if products else "SBI Banking Product"
    event_type = event.get("event_type", "GENERAL")
    name = profile.get("name", "Valued Customer")

    # Try LLM first
    llm_result = _try_llm_generation(state)

    if llm_result:
        message = llm_result
        source = llm_result.get("source", "google-gemini")
    else:
        # Fallback to templates
        templates = MESSAGE_TEMPLATES.get(event_type, DEFAULT_TEMPLATE)
        message = {
            "full_message": templates["full"].format(name=name, product=product_name),
            "sms_message": templates["sms"].format(name=name, product=product_name),
            "whatsapp_message": templates["whatsapp"].format(name=name, product=product_name),
            "push_title": templates["push_title"].format(product=product_name),
            "push_body": templates["push_body"].format(product=product_name),
            "source": "template",
        }

    duration = int((time.time() - start) * 1000)

    trace.append({
        "node": "message_personalisation",
        "duration_ms": duration,
        "status": "COMPLETED",
        "input_summary": f"Event: {event_type}, Product: {product_name}, Customer: {name}",
        "output_summary": f"Generated {len(message) - 1} message variants via {message.get('source', 'template')}",
        "details": {"product": product_name, "source": message.get("source", "template")},
    })

    return {
        **state,
        "personalised_message": message,
        "execution_trace": trace,
    }
