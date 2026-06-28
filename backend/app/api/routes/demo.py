"""
LifeSync — Demo API Routes
Handles live demo functionality: WhatsApp message delivery via CallMeBot.
"""

import urllib.request
import urllib.parse
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter(prefix="/demo", tags=["demo"])


class WhatsAppRequest(BaseModel):
    name: str
    phone: str
    api_key: str
    event_type: str
    message: str


class WhatsAppResponse(BaseModel):
    success: bool
    message: str
    delivery_method: str


@router.post("/send-whatsapp", response_model=WhatsAppResponse)
def send_whatsapp_message(req: WhatsAppRequest):
    """
    Send a personalized WhatsApp message via CallMeBot free API.
    
    CallMeBot Setup (one-time):
    1. Save +34 644 71 88 82 on WhatsApp
    2. Send: "I allow callmebot to send me messages"
    3. You'll receive an API key
    """
    if not req.phone or not req.api_key or not req.message:
        raise HTTPException(status_code=400, detail="Phone, API key, and message are required")

    # Clean phone number
    clean_phone = req.phone.strip().replace(" ", "").replace("-", "")
    if not clean_phone.startswith("+"):
        if clean_phone.startswith("91") and len(clean_phone) == 12:
            clean_phone = "+" + clean_phone
        elif len(clean_phone) == 10:
            clean_phone = "+91" + clean_phone

    # Prepare CallMeBot API URL
    encoded_message = urllib.parse.quote(req.message)
    encoded_phone = urllib.parse.quote(clean_phone)
    api_key = urllib.parse.quote(req.api_key.strip())

    url = f"https://api.callmebot.com/whatsapp.php?phone={encoded_phone}&text={encoded_message}&apikey={api_key}"

    try:
        # Make the API call
        api_req = urllib.request.Request(url, method="GET")
        api_req.add_header("User-Agent", "LifeSync/1.0")

        with urllib.request.urlopen(api_req, timeout=15) as response:
            response_text = response.read().decode("utf-8", errors="ignore")
            status = response.getcode()

            if status == 200:
                print(f"✅ WhatsApp message sent to {clean_phone} for event {req.event_type}")
                return WhatsAppResponse(
                    success=True,
                    message=f"Message sent successfully to {clean_phone}",
                    delivery_method="callmebot_whatsapp",
                )
            else:
                print(f"⚠ CallMeBot returned status {status}: {response_text[:200]}")
                return WhatsAppResponse(
                    success=False,
                    message=f"CallMeBot returned status {status}. Check your API key.",
                    delivery_method="callmebot_whatsapp",
                )

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="ignore") if e.fp else ""
        print(f"⚠ CallMeBot HTTP error {e.code}: {error_body[:200]}")
        
        if e.code == 403:
            raise HTTPException(
                status_code=400,
                detail="Invalid API key. Please re-register with CallMeBot."
            )
        elif e.code == 429:
            raise HTTPException(
                status_code=429,
                detail="Rate limited. Wait 30 seconds and try again."
            )
        else:
            raise HTTPException(
                status_code=502,
                detail=f"CallMeBot error {e.code}: {error_body[:100]}"
            )

    except urllib.error.URLError as e:
        print(f"⚠ CallMeBot connection error: {e.reason}")
        raise HTTPException(
            status_code=502,
            detail=f"Could not connect to CallMeBot: {str(e.reason)}"
        )

    except Exception as e:
        print(f"⚠ Unexpected error sending WhatsApp: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
