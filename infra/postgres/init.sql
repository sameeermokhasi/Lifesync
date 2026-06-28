-- LifeSync Database Schema
-- PostgreSQL 15

-- ============================================================
-- ENUM TYPES
-- ============================================================

CREATE TYPE account_type AS ENUM ('SAVINGS', 'CURRENT', 'SALARY');
CREATE TYPE customer_segment AS ENUM ('MASS', 'PREMIUM', 'HNI');
CREATE TYPE transaction_type AS ENUM ('CREDIT', 'DEBIT');
CREATE TYPE transaction_category AS ENUM (
    'SALARY', 'RENT', 'MEDICAL', 'EDUCATION', 'JEWELLERY',
    'FOOD', 'TRAVEL', 'INSURANCE', 'EMI', 'INVESTMENT',
    'UTILITIES', 'RETAIL', 'OTHER'
);
CREATE TYPE transaction_channel AS ENUM ('UPI', 'NEFT', 'IMPS', 'ATM', 'POS');
CREATE TYPE life_event_type AS ENUM (
    'MARRIAGE', 'NEW_CHILD', 'JOB_LOSS', 'HOME_PURCHASE',
    'EDUCATION_START', 'RETIREMENT_APPROACHING', 'MEDICAL_CRISIS',
    'INCOME_SPIKE', 'DIGITAL_ADOPTION', 'TRAVEL_PATTERN'
);
CREATE TYPE event_status AS ENUM ('DETECTED', 'ACTIONED', 'DISMISSED');
CREATE TYPE nudge_channel AS ENUM ('WHATSAPP', 'SMS', 'YONO', 'EMAIL', 'IVR');
CREATE TYPE nudge_status AS ENUM (
    'PENDING', 'SENT', 'DELIVERED', 'READ',
    'ACCEPTED', 'REJECTED', 'OPTED_OUT'
);

-- ============================================================
-- TABLES
-- ============================================================

CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    phone VARCHAR(15),
    email VARCHAR(200),
    date_of_birth DATE,
    account_type account_type NOT NULL DEFAULT 'SAVINGS',
    kyc_status VARCHAR(20) NOT NULL DEFAULT 'COMPLETE',
    segment customer_segment NOT NULL DEFAULT 'MASS',
    yono_active BOOLEAN NOT NULL DEFAULT false,
    whatsapp_opted_in BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    amount DECIMAL(15, 2) NOT NULL,
    transaction_type transaction_type NOT NULL,
    category transaction_category NOT NULL DEFAULT 'OTHER',
    merchant_name VARCHAR(200),
    merchant_category_code VARCHAR(10),
    channel transaction_channel NOT NULL DEFAULT 'UPI',
    balance_after DECIMAL(15, 2),
    transaction_date TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE life_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    event_type life_event_type NOT NULL,
    confidence_score FLOAT NOT NULL DEFAULT 0.0,
    detected_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    supporting_signals JSONB DEFAULT '[]'::jsonb,
    status event_status NOT NULL DEFAULT 'DETECTED',
    model_version VARCHAR(50) DEFAULT 'v1.0'
);

CREATE TABLE nudges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    life_event_id UUID REFERENCES life_events(id) ON DELETE SET NULL,
    product_recommended VARCHAR(200),
    message_text TEXT,
    channel nudge_channel NOT NULL DEFAULT 'SMS',
    status nudge_status NOT NULL DEFAULT 'PENDING',
    sent_at TIMESTAMP WITH TIME ZONE,
    responded_at TIMESTAMP WITH TIME ZONE,
    response_type VARCHAR(50),
    agent_trace JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE customer_features (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID UNIQUE NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    feature_vector JSONB DEFAULT '{}'::jsonb,
    salary_active BOOLEAN DEFAULT false,
    avg_monthly_spend DECIMAL(15, 2) DEFAULT 0,
    medical_spend_30d DECIMAL(15, 2) DEFAULT 0,
    education_spend_30d DECIMAL(15, 2) DEFAULT 0,
    jewellery_spend_30d DECIMAL(15, 2) DEFAULT 0,
    joint_accounts_count INTEGER DEFAULT 0,
    emi_count INTEGER DEFAULT 0,
    emi_total_monthly DECIMAL(15, 2) DEFAULT 0,
    last_salary_credit DATE,
    salary_gap_days INTEGER DEFAULT 0,
    yono_sessions_30d INTEGER DEFAULT 0,
    upi_frequency_30d INTEGER DEFAULT 0,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE model_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_version VARCHAR(50) NOT NULL,
    event_type life_event_type NOT NULL,
    precision_score FLOAT,
    recall_score FLOAT,
    f1_score FLOAT,
    training_samples INTEGER,
    trained_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX idx_transactions_customer_id ON transactions(customer_id);
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
CREATE INDEX idx_transactions_category ON transactions(category);
CREATE INDEX idx_transactions_customer_date ON transactions(customer_id, transaction_date DESC);

CREATE INDEX idx_life_events_customer_id ON life_events(customer_id);
CREATE INDEX idx_life_events_status ON life_events(status);
CREATE INDEX idx_life_events_event_type ON life_events(event_type);
CREATE INDEX idx_life_events_detected_at ON life_events(detected_at);

CREATE INDEX idx_nudges_customer_id ON nudges(customer_id);
CREATE INDEX idx_nudges_status ON nudges(status);
CREATE INDEX idx_nudges_sent_at ON nudges(sent_at);
CREATE INDEX idx_nudges_life_event_id ON nudges(life_event_id);

CREATE INDEX idx_customer_features_customer_id ON customer_features(customer_id);
