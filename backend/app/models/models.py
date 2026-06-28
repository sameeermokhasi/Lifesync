"""
LifeSync — SQLAlchemy ORM Models
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, Integer, Boolean, DateTime, Date,
    Numeric, Text, ForeignKey, Enum as SAEnum, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


# ============================================================
# ENUMS
# ============================================================

class AccountType(str, enum.Enum):
    SAVINGS = "SAVINGS"
    CURRENT = "CURRENT"
    SALARY = "SALARY"

class CustomerSegment(str, enum.Enum):
    MASS = "MASS"
    PREMIUM = "PREMIUM"
    HNI = "HNI"

class TransactionType(str, enum.Enum):
    CREDIT = "CREDIT"
    DEBIT = "DEBIT"

class TransactionCategory(str, enum.Enum):
    SALARY = "SALARY"
    RENT = "RENT"
    MEDICAL = "MEDICAL"
    EDUCATION = "EDUCATION"
    JEWELLERY = "JEWELLERY"
    FOOD = "FOOD"
    TRAVEL = "TRAVEL"
    INSURANCE = "INSURANCE"
    EMI = "EMI"
    INVESTMENT = "INVESTMENT"
    UTILITIES = "UTILITIES"
    RETAIL = "RETAIL"
    OTHER = "OTHER"

class TransactionChannel(str, enum.Enum):
    UPI = "UPI"
    NEFT = "NEFT"
    IMPS = "IMPS"
    ATM = "ATM"
    POS = "POS"

class LifeEventType(str, enum.Enum):
    MARRIAGE = "MARRIAGE"
    NEW_CHILD = "NEW_CHILD"
    JOB_LOSS = "JOB_LOSS"
    HOME_PURCHASE = "HOME_PURCHASE"
    EDUCATION_START = "EDUCATION_START"
    RETIREMENT_APPROACHING = "RETIREMENT_APPROACHING"
    MEDICAL_CRISIS = "MEDICAL_CRISIS"
    INCOME_SPIKE = "INCOME_SPIKE"
    DIGITAL_ADOPTION = "DIGITAL_ADOPTION"
    TRAVEL_PATTERN = "TRAVEL_PATTERN"

class EventStatus(str, enum.Enum):
    DETECTED = "DETECTED"
    ACTIONED = "ACTIONED"
    DISMISSED = "DISMISSED"

class NudgeChannel(str, enum.Enum):
    WHATSAPP = "WHATSAPP"
    SMS = "SMS"
    YONO = "YONO"
    EMAIL = "EMAIL"
    IVR = "IVR"

class NudgeStatus(str, enum.Enum):
    PENDING = "PENDING"
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    READ = "READ"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    OPTED_OUT = "OPTED_OUT"


# ============================================================
# MODELS
# ============================================================

class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_number = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    phone = Column(String(15))
    email = Column(String(200))
    date_of_birth = Column(Date)
    account_type = Column(SAEnum("SAVINGS", "CURRENT", "SALARY", name="account_type", create_type=False), default="SAVINGS")
    kyc_status = Column(String(20), default="COMPLETE")
    segment = Column(SAEnum("MASS", "PREMIUM", "HNI", name="customer_segment", create_type=False), default="MASS")
    yono_active = Column(Boolean, default=False)
    whatsapp_opted_in = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="customer", lazy="dynamic")
    life_events = relationship("LifeEvent", back_populates="customer", lazy="dynamic")
    nudges = relationship("Nudge", back_populates="customer", lazy="dynamic")
    features = relationship("CustomerFeature", back_populates="customer", uselist=False)


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    transaction_type = Column(SAEnum("CREDIT", "DEBIT", name="transaction_type", create_type=False), nullable=False)
    category = Column(SAEnum(*[c.value for c in TransactionCategory], name="transaction_category", create_type=False), default="OTHER")
    merchant_name = Column(String(200))
    merchant_category_code = Column(String(10))
    channel = Column(SAEnum("UPI", "NEFT", "IMPS", "ATM", "POS", name="transaction_channel", create_type=False), default="UPI")
    balance_after = Column(Numeric(15, 2))
    transaction_date = Column(DateTime(timezone=True), default=datetime.utcnow)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    customer = relationship("Customer", back_populates="transactions")


class LifeEvent(Base):
    __tablename__ = "life_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(SAEnum(*[e.value for e in LifeEventType], name="life_event_type", create_type=False), nullable=False)
    confidence_score = Column(Float, default=0.0)
    detected_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    supporting_signals = Column(JSON, default=list)
    status = Column(SAEnum("DETECTED", "ACTIONED", "DISMISSED", name="event_status", create_type=False), default="DETECTED")
    model_version = Column(String(50), default="v1.0")

    customer = relationship("Customer", back_populates="life_events")
    nudges = relationship("Nudge", back_populates="life_event")


class Nudge(Base):
    __tablename__ = "nudges"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    life_event_id = Column(UUID(as_uuid=True), ForeignKey("life_events.id", ondelete="SET NULL"))
    product_recommended = Column(String(200))
    message_text = Column(Text)
    channel = Column(SAEnum("WHATSAPP", "SMS", "YONO", "EMAIL", "IVR", name="nudge_channel", create_type=False), default="SMS")
    status = Column(SAEnum(*[s.value for s in NudgeStatus], name="nudge_status", create_type=False), default="PENDING")
    sent_at = Column(DateTime(timezone=True))
    responded_at = Column(DateTime(timezone=True))
    response_type = Column(String(50))
    agent_trace = Column(JSON, default=dict)

    customer = relationship("Customer", back_populates="nudges")
    life_event = relationship("LifeEvent", back_populates="nudges")


class CustomerFeature(Base):
    __tablename__ = "customer_features"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), unique=True, nullable=False)
    feature_vector = Column(JSON, default=dict)
    salary_active = Column(Boolean, default=False)
    avg_monthly_spend = Column(Numeric(15, 2), default=0)
    medical_spend_30d = Column(Numeric(15, 2), default=0)
    education_spend_30d = Column(Numeric(15, 2), default=0)
    jewellery_spend_30d = Column(Numeric(15, 2), default=0)
    joint_accounts_count = Column(Integer, default=0)
    emi_count = Column(Integer, default=0)
    emi_total_monthly = Column(Numeric(15, 2), default=0)
    last_salary_credit = Column(Date)
    salary_gap_days = Column(Integer, default=0)
    yono_sessions_30d = Column(Integer, default=0)
    upi_frequency_30d = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("Customer", back_populates="features")


class ModelMetric(Base):
    __tablename__ = "model_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_version = Column(String(50), nullable=False)
    event_type = Column(SAEnum(*[e.value for e in LifeEventType], name="life_event_type", create_type=False), nullable=False)
    precision_score = Column(Float)
    recall_score = Column(Float)
    f1_score = Column(Float)
    training_samples = Column(Integer)
    trained_at = Column(DateTime(timezone=True), default=datetime.utcnow)
