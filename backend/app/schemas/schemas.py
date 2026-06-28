"""
LifeSync — Pydantic Schemas for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from uuid import UUID


# ============================================================
# CUSTOMER SCHEMAS
# ============================================================

class CustomerSummary(BaseModel):
    id: str
    account_number: str
    name: str
    phone: Optional[str] = None
    segment: str
    yono_active: bool = False
    whatsapp_opted_in: bool = False
    kyc_status: str = "COMPLETE"
    latest_event_type: Optional[str] = None
    latest_event_confidence: Optional[float] = None
    pending_nudges: int = 0

    class Config:
        from_attributes = True


class CustomerDetail(BaseModel):
    id: str
    account_number: str
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    account_type: str = "SAVINGS"
    kyc_status: str = "COMPLETE"
    segment: str = "MASS"
    yono_active: bool = False
    whatsapp_opted_in: bool = False
    created_at: Optional[datetime] = None
    features: Optional[dict] = None
    life_events: list = []
    nudges: list = []
    transactions: list = []

    class Config:
        from_attributes = True


# ============================================================
# TRANSACTION SCHEMAS
# ============================================================

class TransactionCreate(BaseModel):
    amount: float
    category: str = "OTHER"
    merchant_name: str = "Unknown Merchant"
    transaction_type: str = "DEBIT"
    channel: str = "UPI"


class TransactionResponse(BaseModel):
    id: str
    customer_id: str
    amount: float
    transaction_type: str
    category: str
    merchant_name: Optional[str] = None
    channel: str
    balance_after: Optional[float] = None
    transaction_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class SimulateTransactionRequest(BaseModel):
    amount: float
    category: str = "OTHER"
    merchant_name: str = "Unknown Merchant"
    transaction_type: str = "DEBIT"
    channel: str = "UPI"


class SimulateTransactionResponse(BaseModel):
    transaction_id: str
    features_updated: bool
    events_detected: list = []


# ============================================================
# LIFE EVENT SCHEMAS
# ============================================================

class LifeEventResponse(BaseModel):
    id: str
    customer_id: str
    customer_name: Optional[str] = None
    customer_account: Optional[str] = None
    customer_segment: Optional[str] = None
    event_type: str
    confidence_score: float
    detected_at: Optional[datetime] = None
    supporting_signals: list = []
    status: str = "DETECTED"
    model_version: Optional[str] = None
    top_features: list = []
    nudge_status: Optional[str] = None

    class Config:
        from_attributes = True


class EventActionResponse(BaseModel):
    event_id: str
    agent_trace: list = []
    nudge_created: bool = False
    nudge_id: Optional[str] = None
    message: str = ""


# ============================================================
# NUDGE SCHEMAS
# ============================================================

class NudgeResponse(BaseModel):
    id: str
    customer_id: str
    customer_name: Optional[str] = None
    life_event_id: Optional[str] = None
    event_type: Optional[str] = None
    product_recommended: Optional[str] = None
    message_text: Optional[str] = None
    channel: str = "SMS"
    status: str = "PENDING"
    sent_at: Optional[datetime] = None
    responded_at: Optional[datetime] = None
    response_type: Optional[str] = None
    agent_trace: Optional[dict] = None

    class Config:
        from_attributes = True


class NudgeFeedbackRequest(BaseModel):
    response_type: str  # ACCEPTED | REJECTED | OPTED_OUT | IGNORED


# ============================================================
# ANALYTICS SCHEMAS
# ============================================================

class AnalyticsOverview(BaseModel):
    total_customers: int = 0
    events_detected_today: int = 0
    events_detected_7d: int = 0
    nudges_sent_7d: int = 0
    nudge_acceptance_rate: float = 0.0
    top_events_by_frequency: list = []
    conversion_by_channel: dict = {}
    model_performance: dict = {}


class EventTimelineEntry(BaseModel):
    date: str
    event_type: str
    count: int


class FunnelStep(BaseModel):
    stage: str
    count: int
    percentage: float


# ============================================================
# PAGINATION
# ============================================================

class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int
