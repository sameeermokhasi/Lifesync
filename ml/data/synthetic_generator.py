"""
LifeSync — Synthetic Banking Data Generator
Generates 500 customers with 12-18 months of realistic transaction history.
~30% of customers have injected life event patterns.
"""

import uuid
import random
import json
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import Optional

import psycopg2
from psycopg2.extras import execute_values
from faker import Faker

fake = Faker("en_IN")

# ============================================================
# CONFIGURATION
# ============================================================

NUM_CUSTOMERS = 500
LIFE_EVENT_INJECTION_RATE = 0.30

SEGMENTS = {
    "MASS": {"weight": 0.40, "salary_range": (25000, 60000), "channels": ["UPI", "ATM", "IMPS"]},
    "PREMIUM": {"weight": 0.35, "salary_range": (60000, 200000), "channels": ["UPI", "NEFT", "IMPS", "POS"]},
    "HNI": {"weight": 0.25, "salary_range": (200000, 800000), "channels": ["NEFT", "IMPS", "POS", "UPI"]},
}

MERCHANT_NAMES = {
    "SALARY": ["Employer Salary Credit", "Company Payroll", "HR Salary Transfer"],
    "RENT": ["Landlord Rent", "Property Rent Payment", "Housing Rent"],
    "MEDICAL": ["Apollo Hospitals", "Max Healthcare", "Fortis Hospital", "MedPlus Pharmacy",
                "Practo Health", "PharmEasy", "1mg Medicines", "AIIMS Hospital"],
    "EDUCATION": ["DPS School Fees", "IIT Fees Payment", "Byju's Learning", "Unacademy Plus",
                  "Delhi University", "CBSE Board", "Kendriya Vidyalaya", "Ryan International"],
    "JEWELLERY": ["Tanishq Jewellers", "Kalyan Jewellers", "Malabar Gold", "PC Jeweller",
                  "Joyalukkas", "CaratLane"],
    "FOOD": ["Swiggy", "Zomato", "BigBasket", "Blinkit", "DMart", "Reliance Fresh"],
    "TRAVEL": ["MakeMyTrip", "Goibibo", "IRCTC", "Cleartrip", "Yatra.com", "OYO Rooms",
               "Taj Hotels", "ITC Hotels"],
    "INSURANCE": ["LIC Premium", "SBI Life Insurance", "HDFC Life", "Max Life Insurance"],
    "EMI": ["Home Loan EMI", "Car Loan EMI", "Personal Loan EMI", "Education Loan EMI"],
    "INVESTMENT": ["SBI Mutual Fund", "HDFC MF SIP", "Zerodha", "Groww", "Coin by Zerodha"],
    "UTILITIES": ["BSES Electricity", "Tata Power", "Indane Gas", "Mahanagar Gas",
                  "Airtel Broadband", "Jio Recharge", "BSNL"],
    "RETAIL": ["Amazon India", "Flipkart", "Myntra", "Croma", "Reliance Digital",
               "Urban Ladder", "Pepperfry", "IKEA"],
    "OTHER": ["ATM Withdrawal", "Cash Deposit", "Fund Transfer", "UPI Payment"],
}

LIFE_EVENTS_TO_INJECT = ["MARRIAGE", "NEW_CHILD", "JOB_LOSS", "HOME_PURCHASE", "EDUCATION_START"]

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "lifesync",
    "user": "lifesync",
    "password": "lifesync123",
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def random_date_between(start: date, end: date) -> date:
    delta = (end - start).days
    if delta <= 0:
        return start
    return start + timedelta(days=random.randint(0, delta))


def generate_account_number() -> str:
    return f"SBI{random.randint(10000000000, 99999999999)}"


def pick_segment() -> str:
    r = random.random()
    if r < 0.40:
        return "MASS"
    elif r < 0.75:
        return "PREMIUM"
    else:
        return "HNI"


# ============================================================
# CUSTOMER GENERATOR
# ============================================================

def generate_customer() -> dict:
    segment = pick_segment()
    seg_config = SEGMENTS[segment]
    dob = fake.date_of_birth(minimum_age=22, maximum_age=65)
    yono_active = random.random() < (0.3 if segment == "MASS" else 0.6 if segment == "PREMIUM" else 0.8)
    whatsapp = random.random() < 0.65

    return {
        "id": str(uuid.uuid4()),
        "account_number": generate_account_number(),
        "name": fake.name(),
        "phone": f"+91{random.randint(7000000000, 9999999999)}",
        "email": fake.email(),
        "date_of_birth": dob,
        "account_type": random.choice(["SAVINGS", "SALARY", "CURRENT"]),
        "kyc_status": random.choice(["COMPLETE", "COMPLETE", "COMPLETE", "PENDING"]),
        "segment": segment,
        "yono_active": yono_active,
        "whatsapp_opted_in": whatsapp,
        "monthly_salary": random.randint(*seg_config["salary_range"]),
        "preferred_channels": seg_config["channels"],
    }


# ============================================================
# TRANSACTION GENERATORS
# ============================================================

def generate_base_transactions(customer: dict, start_date: date, end_date: date) -> list:
    """Generate normal baseline transactions for a customer."""
    transactions = []
    salary = customer["monthly_salary"]
    segment = customer["segment"]
    balance = float(salary) * random.uniform(1.5, 4.0)

    current = start_date
    while current <= end_date:
        month_txns = []

        # Salary credit (1st or last day of month)
        salary_day = current.replace(day=min(random.choice([1, 28, 30]), 28))
        if salary_day >= start_date:
            sal_amount = salary * random.uniform(0.95, 1.05)
            balance += sal_amount
            month_txns.append({
                "amount": round(sal_amount, 2),
                "transaction_type": "CREDIT",
                "category": "SALARY",
                "merchant_name": random.choice(MERCHANT_NAMES["SALARY"]),
                "channel": "NEFT",
                "balance_after": round(balance, 2),
                "transaction_date": salary_day,
            })

        # Rent (if applicable, ~60% of customers)
        if random.random() < 0.6:
            rent = salary * random.uniform(0.15, 0.30)
            balance -= rent
            month_txns.append({
                "amount": round(rent, 2),
                "transaction_type": "DEBIT",
                "category": "RENT",
                "merchant_name": random.choice(MERCHANT_NAMES["RENT"]),
                "channel": "NEFT",
                "balance_after": round(balance, 2),
                "transaction_date": current.replace(day=min(random.randint(1, 5), 28)),
            })

        # Utilities (1-3 per month)
        for _ in range(random.randint(1, 3)):
            amt = random.uniform(500, 3000)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "UTILITIES",
                "merchant_name": random.choice(MERCHANT_NAMES["UTILITIES"]),
                "channel": random.choice(["UPI", "NEFT"]),
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Food & groceries (8-20 per month depending on segment)
        food_count = random.randint(8, 15) if segment == "MASS" else random.randint(12, 20)
        for _ in range(food_count):
            amt = random.uniform(100, 2000) if segment == "MASS" else random.uniform(200, 5000)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "FOOD",
                "merchant_name": random.choice(MERCHANT_NAMES["FOOD"]),
                "channel": "UPI",
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Retail (2-5 per month)
        for _ in range(random.randint(2, 5)):
            amt = random.uniform(500, 8000) if segment == "MASS" else random.uniform(1000, 25000)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "RETAIL",
                "merchant_name": random.choice(MERCHANT_NAMES["RETAIL"]),
                "channel": random.choice(customer["preferred_channels"]),
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Travel (0-2 per month, higher for premium/HNI)
        travel_chance = 0.1 if segment == "MASS" else 0.25 if segment == "PREMIUM" else 0.35
        if random.random() < travel_chance:
            amt = random.uniform(2000, 15000) if segment == "MASS" else random.uniform(5000, 50000)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "TRAVEL",
                "merchant_name": random.choice(MERCHANT_NAMES["TRAVEL"]),
                "channel": random.choice(["POS", "UPI", "NEFT"]),
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Occasional medical (small, routine)
        if random.random() < 0.15:
            amt = random.uniform(200, 2000)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "MEDICAL",
                "merchant_name": random.choice(["MedPlus Pharmacy", "1mg Medicines", "Apollo Pharmacy"]),
                "channel": "UPI",
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # EMI payments (if segment is Premium/HNI, ~40% chance)
        if segment in ["PREMIUM", "HNI"] and random.random() < 0.4:
            emi_amt = salary * random.uniform(0.05, 0.15)
            balance -= emi_amt
            month_txns.append({
                "amount": round(emi_amt, 2),
                "transaction_type": "DEBIT",
                "category": "EMI",
                "merchant_name": random.choice(MERCHANT_NAMES["EMI"]),
                "channel": "NEFT",
                "balance_after": round(balance, 2),
                "transaction_date": current.replace(day=min(random.randint(5, 10), 28)),
            })

        # Investment (HNI more likely)
        inv_chance = 0.05 if segment == "MASS" else 0.2 if segment == "PREMIUM" else 0.5
        if random.random() < inv_chance:
            amt = salary * random.uniform(0.05, 0.20)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "INVESTMENT",
                "merchant_name": random.choice(MERCHANT_NAMES["INVESTMENT"]),
                "channel": "NEFT",
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Insurance (quarterly/annual)
        if current.month in [1, 4, 7, 10] and random.random() < 0.3:
            amt = salary * random.uniform(0.05, 0.15)
            balance -= amt
            month_txns.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "INSURANCE",
                "merchant_name": random.choice(MERCHANT_NAMES["INSURANCE"]),
                "channel": "NEFT",
                "balance_after": round(balance, 2),
                "transaction_date": random_date_between(current, min(current + timedelta(days=27), end_date)),
            })

        # Ensure balance doesn't go too negative
        if balance < 0:
            balance = float(salary) * random.uniform(0.5, 1.5)

        transactions.extend(month_txns)

        # Move to next month
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1, day=1)
        else:
            current = current.replace(month=current.month + 1, day=1)

    return transactions


# ============================================================
# LIFE EVENT PATTERN INJECTORS
# ============================================================

def inject_marriage_pattern(customer: dict, transactions: list, event_month: date) -> dict:
    """Inject marriage signals: jewellery, hotel, travel spikes."""
    salary = customer["monthly_salary"]
    signals = []

    # Large jewellery purchases (1-3 transactions)
    for _ in range(random.randint(1, 3)):
        amt = random.uniform(50000, 300000) if customer["segment"] != "MASS" else random.uniform(30000, 100000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "JEWELLERY",
            "merchant_name": random.choice(MERCHANT_NAMES["JEWELLERY"]),
            "channel": random.choice(["POS", "NEFT"]),
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month, event_month + timedelta(days=25)),
        })
        signals.append(f"Jewellery purchase: ₹{amt:,.0f}")

    # Hotel/travel bookings
    for _ in range(random.randint(2, 4)):
        amt = random.uniform(10000, 80000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "TRAVEL",
            "merchant_name": random.choice(["Taj Hotels", "ITC Hotels", "Oberoi Hotels", "Wedding Venue Booking"]),
            "channel": "NEFT",
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month - timedelta(days=15), event_month + timedelta(days=20)),
        })
        signals.append(f"Hotel/venue booking: ₹{amt:,.0f}")

    # New recurring transfer (joint account / spouse)
    for i in range(3):
        m = event_month + timedelta(days=30 * i)
        if m <= date.today():
            transactions.append({
                "amount": round(salary * random.uniform(0.1, 0.2), 2),
                "transaction_type": "DEBIT",
                "category": "OTHER",
                "merchant_name": "Joint Account Transfer",
                "channel": "IMPS",
                "balance_after": round(salary * 2, 2),
                "transaction_date": m + timedelta(days=random.randint(1, 5)),
            })
    signals.append("New recurring transfer to joint account detected")

    return {
        "event_type": "MARRIAGE",
        "detected_at": event_month + timedelta(days=random.randint(5, 20)),
        "confidence_score": round(random.uniform(0.72, 0.95), 3),
        "supporting_signals": signals,
    }


def inject_new_child_pattern(customer: dict, transactions: list, event_month: date) -> dict:
    """Inject new child signals: medical spike, pharmacy, baby products."""
    salary = customer["monthly_salary"]
    signals = []

    # Hospital visits (delivery)
    for _ in range(random.randint(2, 5)):
        amt = random.uniform(15000, 150000) if customer["segment"] != "MASS" else random.uniform(5000, 50000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "MEDICAL",
            "merchant_name": random.choice(["Apollo Hospitals", "Fortis Hospital", "Max Healthcare", "Cloudnine Hospital"]),
            "channel": "NEFT",
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month, event_month + timedelta(days=15)),
        })
        signals.append(f"Hospital payment: ₹{amt:,.0f}")

    # Pharmacy recurring
    for i in range(4):
        m = event_month + timedelta(days=15 * i)
        if m <= date.today():
            amt = random.uniform(500, 3000)
            transactions.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "MEDICAL",
                "merchant_name": random.choice(["MedPlus Pharmacy", "Apollo Pharmacy", "PharmEasy"]),
                "channel": "UPI",
                "balance_after": round(salary * 2, 2),
                "transaction_date": m,
            })
    signals.append("Recurring pharmacy spend detected")

    # Baby products
    for _ in range(random.randint(2, 5)):
        amt = random.uniform(1000, 10000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "RETAIL",
            "merchant_name": random.choice(["FirstCry", "BabyOye", "Mothercare", "Chicco Baby Store"]),
            "channel": "UPI",
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month + timedelta(days=5), event_month + timedelta(days=60)),
        })
        signals.append(f"Baby product purchase: ₹{amt:,.0f}")

    return {
        "event_type": "NEW_CHILD",
        "detected_at": event_month + timedelta(days=random.randint(10, 30)),
        "confidence_score": round(random.uniform(0.75, 0.93), 3),
        "supporting_signals": signals[:5],
    }


def inject_job_loss_pattern(customer: dict, transactions: list, event_month: date) -> dict:
    """Inject job loss signals: salary stops, savings withdrawal, EMI stress."""
    salary = customer["monthly_salary"]
    signals = []

    # Remove salary credits after event_month (already generated base txns will have them,
    # so we mark them for removal by setting a flag)
    # Instead, we add savings withdrawals
    for i in range(3):
        m = event_month + timedelta(days=30 * i + random.randint(5, 15))
        if m <= date.today():
            amt = salary * random.uniform(0.3, 0.6)
            transactions.append({
                "amount": round(amt, 2),
                "transaction_type": "DEBIT",
                "category": "OTHER",
                "merchant_name": "ATM Withdrawal",
                "channel": "ATM",
                "balance_after": round(salary * (2 - i * 0.5), 2),
                "transaction_date": m,
            })
    signals.append(f"Salary credit gap > 60 days")
    signals.append("Increased savings withdrawals detected")
    signals.append("Reduction in UPI transaction frequency")

    # Flag this customer to have salary removed in later months
    customer["_job_loss_month"] = event_month

    return {
        "event_type": "JOB_LOSS",
        "detected_at": event_month + timedelta(days=random.randint(45, 75)),
        "confidence_score": round(random.uniform(0.78, 0.94), 3),
        "supporting_signals": signals,
    }


def inject_home_purchase_pattern(customer: dict, transactions: list, event_month: date) -> dict:
    """Inject home purchase signals: large transfer, new EMI, utility connections."""
    salary = customer["monthly_salary"]
    signals = []

    # Large transfer to builder
    amt = random.uniform(500000, 5000000) if customer["segment"] != "MASS" else random.uniform(200000, 1000000)
    transactions.append({
        "amount": round(amt, 2),
        "transaction_type": "DEBIT",
        "category": "OTHER",
        "merchant_name": random.choice(["DLF Builder", "Godrej Properties", "Prestige Group", "Registry Office"]),
        "channel": "NEFT",
        "balance_after": round(salary * 2, 2),
        "transaction_date": event_month + timedelta(days=random.randint(1, 10)),
    })
    signals.append(f"Large real estate transfer: ₹{amt:,.0f}")

    # New home loan EMI starts
    emi_amt = salary * random.uniform(0.25, 0.40)
    for i in range(3):
        m = event_month + timedelta(days=30 * (i + 1))
        if m <= date.today():
            transactions.append({
                "amount": round(emi_amt, 2),
                "transaction_type": "DEBIT",
                "category": "EMI",
                "merchant_name": "Home Loan EMI - SBI",
                "channel": "NEFT",
                "balance_after": round(salary * 2, 2),
                "transaction_date": m + timedelta(days=random.randint(1, 5)),
            })
    signals.append(f"New home loan EMI: ₹{emi_amt:,.0f}/month")

    # New utility connections
    for util in ["BSES Electricity - New Connection", "Indane Gas - New Connection"]:
        transactions.append({
            "amount": round(random.uniform(1000, 5000), 2),
            "transaction_type": "DEBIT",
            "category": "UTILITIES",
            "merchant_name": util,
            "channel": "UPI",
            "balance_after": round(salary * 2, 2),
            "transaction_date": event_month + timedelta(days=random.randint(15, 45)),
        })
    signals.append("New utility connections detected")

    # Furniture/interior spend
    for _ in range(random.randint(2, 5)):
        amt = random.uniform(5000, 80000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "RETAIL",
            "merchant_name": random.choice(["Urban Ladder", "Pepperfry", "IKEA", "HomeCentre"]),
            "channel": random.choice(["UPI", "POS"]),
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month + timedelta(days=20), event_month + timedelta(days=60)),
        })
    signals.append("Furniture/interior spending spike")

    return {
        "event_type": "HOME_PURCHASE",
        "detected_at": event_month + timedelta(days=random.randint(15, 40)),
        "confidence_score": round(random.uniform(0.74, 0.92), 3),
        "supporting_signals": signals,
    }


def inject_education_start_pattern(customer: dict, transactions: list, event_month: date) -> dict:
    """Inject education start signals: school fees, stationery, transport."""
    salary = customer["monthly_salary"]
    signals = []

    # School/college fee (large, recurring)
    fee = random.uniform(15000, 80000) if customer["segment"] != "MASS" else random.uniform(3000, 25000)
    for i in range(3):
        m = event_month + timedelta(days=30 * i)
        if m <= date.today():
            transactions.append({
                "amount": round(fee * random.uniform(0.9, 1.1), 2),
                "transaction_type": "DEBIT",
                "category": "EDUCATION",
                "merchant_name": random.choice(MERCHANT_NAMES["EDUCATION"]),
                "channel": "NEFT",
                "balance_after": round(salary * 2, 2),
                "transaction_date": m + timedelta(days=random.randint(1, 10)),
            })
    signals.append(f"New education fee payment: ₹{fee:,.0f}")

    # Books/stationery
    for _ in range(random.randint(2, 4)):
        amt = random.uniform(500, 5000)
        transactions.append({
            "amount": round(amt, 2),
            "transaction_type": "DEBIT",
            "category": "RETAIL",
            "merchant_name": random.choice(["Amazon Books", "Flipkart Stationery", "Crossword Books"]),
            "channel": "UPI",
            "balance_after": round(salary * 2, 2),
            "transaction_date": random_date_between(event_month, event_month + timedelta(days=30)),
        })
    signals.append("Educational material purchases detected")

    # School transport
    transport_amt = random.uniform(1000, 5000)
    transactions.append({
        "amount": round(transport_amt, 2),
        "transaction_type": "DEBIT",
        "category": "EDUCATION",
        "merchant_name": "School Transport Fee",
        "channel": "UPI",
        "balance_after": round(salary * 2, 2),
        "transaction_date": event_month + timedelta(days=random.randint(5, 20)),
    })
    signals.append(f"School transport payment: ₹{transport_amt:,.0f}")

    return {
        "event_type": "EDUCATION_START",
        "detected_at": event_month + timedelta(days=random.randint(10, 35)),
        "confidence_score": round(random.uniform(0.70, 0.90), 3),
        "supporting_signals": signals,
    }


INJECTORS = {
    "MARRIAGE": inject_marriage_pattern,
    "NEW_CHILD": inject_new_child_pattern,
    "JOB_LOSS": inject_job_loss_pattern,
    "HOME_PURCHASE": inject_home_purchase_pattern,
    "EDUCATION_START": inject_education_start_pattern,
}


# ============================================================
# DATABASE INSERTION
# ============================================================

def insert_customers(conn, customers: list):
    cur = conn.cursor()
    values = [
        (c["id"], c["account_number"], c["name"], c["phone"], c["email"],
         c["date_of_birth"], c["account_type"], c["kyc_status"], c["segment"],
         c["yono_active"], c["whatsapp_opted_in"])
        for c in customers
    ]
    execute_values(cur, """
        INSERT INTO customers (id, account_number, name, phone, email,
            date_of_birth, account_type, kyc_status, segment,
            yono_active, whatsapp_opted_in)
        VALUES %s
    """, values)
    conn.commit()
    cur.close()


def insert_transactions(conn, customer_id: str, transactions: list):
    if not transactions:
        return
    cur = conn.cursor()
    values = [
        (str(uuid.uuid4()), customer_id, t["amount"], t["transaction_type"],
         t["category"], t["merchant_name"], None, t["channel"],
         t["balance_after"], t["transaction_date"])
        for t in transactions
    ]
    # Batch insert in chunks
    chunk_size = 500
    for i in range(0, len(values), chunk_size):
        execute_values(cur, """
            INSERT INTO transactions (id, customer_id, amount, transaction_type,
                category, merchant_name, merchant_category_code, channel,
                balance_after, transaction_date)
            VALUES %s
        """, values[i:i + chunk_size])
    conn.commit()
    cur.close()


def insert_life_event(conn, customer_id: str, event: dict):
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO life_events (id, customer_id, event_type, confidence_score,
            detected_at, supporting_signals, status, model_version)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        str(uuid.uuid4()), customer_id, event["event_type"],
        event["confidence_score"], event["detected_at"],
        json.dumps(event["supporting_signals"]), "DETECTED", "v1.0-synthetic"
    ))
    conn.commit()
    cur.close()


# ============================================================
# MAIN GENERATOR
# ============================================================

def generate_all():
    print("=" * 60)
    print("LifeSync — Synthetic Data Generator")
    print("=" * 60)

    conn = psycopg2.connect(**DB_CONFIG)
    print(f"\n✓ Connected to PostgreSQL")

    # Clear existing data
    cur = conn.cursor()
    cur.execute("TRUNCATE customers CASCADE")
    conn.commit()
    cur.close()
    print("✓ Cleared existing data")

    # Generate customers
    customers = [generate_customer() for _ in range(NUM_CUSTOMERS)]
    insert_customers(conn, customers)
    print(f"✓ Generated {NUM_CUSTOMERS} customers")

    # Date range: 18 months ago to today
    end_date = date.today()
    start_date = end_date - timedelta(days=random.randint(365, 540))

    # Determine which customers get life events
    num_with_events = int(NUM_CUSTOMERS * LIFE_EVENT_INJECTION_RATE)
    event_customers = random.sample(customers, num_with_events)

    event_distribution = {e: 0 for e in LIFE_EVENTS_TO_INJECT}
    total_transactions = 0
    total_events = 0

    for i, customer in enumerate(customers):
        # Generate base transactions
        cust_start = start_date + timedelta(days=random.randint(0, 60))
        transactions = generate_base_transactions(customer, cust_start, end_date)

        # Inject life event if selected
        if customer in event_customers:
            event_type = random.choice(LIFE_EVENTS_TO_INJECT)
            # Event happens in a random month in the last 6 months
            event_month = random_date_between(
                end_date - timedelta(days=180),
                end_date - timedelta(days=30)
            ).replace(day=1)

            injector = INJECTORS[event_type]
            event_data = injector(customer, transactions, event_month)

            # If job loss, filter out salary credits after the event
            if event_type == "JOB_LOSS" and "_job_loss_month" in customer:
                loss_month = customer["_job_loss_month"]
                transactions = [
                    t for t in transactions
                    if not (t["category"] == "SALARY" and t["transaction_date"] > loss_month)
                ]

            insert_life_event(conn, customer["id"], event_data)
            event_distribution[event_type] += 1
            total_events += 1

        # Sort transactions by date
        transactions.sort(key=lambda t: t["transaction_date"])

        # Insert transactions
        insert_transactions(conn, customer["id"], transactions)
        total_transactions += len(transactions)

        if (i + 1) % 50 == 0:
            print(f"  ... processed {i + 1}/{NUM_CUSTOMERS} customers ({total_transactions:,} transactions)")

    # Generate some nudges for actioned events
    cur = conn.cursor()
    cur.execute("SELECT id, customer_id, event_type FROM life_events ORDER BY random() LIMIT %s",
                (int(total_events * 0.6),))
    events_for_nudges = cur.fetchall()

    nudge_count = 0
    for event_id, customer_id, event_type in events_for_nudges:
        channel = random.choice(["WHATSAPP", "SMS", "YONO"])
        status = random.choice(["SENT", "DELIVERED", "READ", "ACCEPTED", "REJECTED"])
        product = {
            "MARRIAGE": "SBI Home Loan",
            "NEW_CHILD": "SBI Life Smart Scholar",
            "JOB_LOSS": "SBI Personal Loan",
            "HOME_PURCHASE": "SBI Home Loan MaxGain",
            "EDUCATION_START": "SBI Scholar Loan",
        }.get(event_type, "SBI Savings Plus")

        cur.execute("""
            INSERT INTO nudges (id, customer_id, life_event_id, product_recommended,
                message_text, channel, status, sent_at, agent_trace)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            str(uuid.uuid4()), customer_id, event_id, product,
            f"Dear Customer, we noticed some changes and wanted to share how {product} could help you.",
            channel, status,
            datetime.now() - timedelta(days=random.randint(1, 30)),
            json.dumps({"nodes_executed": 5, "pipeline": "complete"})
        ))

        # Update life event status
        cur.execute("UPDATE life_events SET status = 'ACTIONED' WHERE id = %s", (event_id,))
        nudge_count += 1

    conn.commit()
    cur.close()

    # Summary
    print("\n" + "=" * 60)
    print("GENERATION SUMMARY")
    print("=" * 60)

    segment_counts = {}
    for c in customers:
        segment_counts[c["segment"]] = segment_counts.get(c["segment"], 0) + 1

    print(f"\n📊 Customers: {NUM_CUSTOMERS}")
    for seg, count in sorted(segment_counts.items()):
        print(f"   {seg}: {count} ({count / NUM_CUSTOMERS * 100:.0f}%)")

    print(f"\n📈 Transactions: {total_transactions:,}")
    print(f"   Avg per customer: {total_transactions // NUM_CUSTOMERS}")

    print(f"\n🎯 Life Events Injected: {total_events}")
    for event, count in sorted(event_distribution.items()):
        print(f"   {event}: {count}")

    print(f"\n📨 Nudges Generated: {nudge_count}")
    print(f"\n✅ Data generation complete!")

    conn.close()


if __name__ == "__main__":
    generate_all()
