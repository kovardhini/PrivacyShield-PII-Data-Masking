
import sqlite3
import random
from faker import Faker
from pathlib import Path
from datetime import datetime, timedelta

fake = Faker()
Faker.seed(42)
random.seed(42)

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "privacyshield.db"
DB_PATH.parent.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

# Create 9 related tables
cur.executescript("""
CREATE TABLE IF NOT EXISTS branches (
    branch_id INTEGER PRIMARY KEY,
    branch_name TEXT,
    city TEXT
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY,
    employee_name TEXT,
    role TEXT,
    branch_id INTEGER,
    FOREIGN KEY(branch_id) REFERENCES branches(branch_id)
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    full_name TEXT,
    email TEXT,
    phone TEXT,
    date_of_birth TEXT,
    address TEXT,
    branch_id INTEGER,
    FOREIGN KEY(branch_id) REFERENCES branches(branch_id)
);

CREATE TABLE IF NOT EXISTS kyc (
    kyc_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    aadhaar_number TEXT,
    pan_number TEXT,
    verification_status TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    account_number TEXT,
    account_type TEXT,
    balance REAL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS cards (
    card_id INTEGER PRIMARY KEY,
    account_id INTEGER,
    card_number TEXT,
    expiry_date TEXT,
    card_type TEXT,
    FOREIGN KEY(account_id) REFERENCES accounts(account_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY,
    account_id INTEGER,
    amount REAL,
    transaction_type TEXT,
    merchant TEXT,
    transaction_date TEXT,
    FOREIGN KEY(account_id) REFERENCES accounts(account_id)
);

CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    issue TEXT,
    description TEXT,
    status TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS login_events (
    event_id INTEGER PRIMARY KEY,
    employee_id INTEGER,
    login_time TEXT,
    ip_address TEXT,
    FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
);
""")

# Clear previous generated data
for table in [
    "login_events", "support_tickets", "transactions",
    "cards", "accounts", "kyc", "customers",
    "employees", "branches"
]:
    cur.execute(f"DELETE FROM {table}")

# Branches
cities = ["Chennai", "Bengaluru", "Mumbai", "Hyderabad", "Delhi"]
for i in range(1, 11):
    cur.execute(
        "INSERT INTO branches VALUES (?, ?, ?)",
        (i, f"Branch {i}", random.choice(cities))
    )

# Employees
roles = ["Support Staff", "Analyst", "Auditor", "Admin"]
for i in range(1, 21):
    cur.execute(
        "INSERT INTO employees VALUES (?, ?, ?, ?)",
        (i, fake.name(), random.choice(roles), random.randint(1, 10))
    )

# Customers and related records
for i in range(1, 1001):
    cur.execute(
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?)",
        (i, fake.name(), fake.email(), fake.numerify("##########"),
         fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
         fake.address().replace("\n", ", "), random.randint(1, 10))
    )

    cur.execute(
        "INSERT INTO kyc VALUES (?, ?, ?, ?, ?)",
        (i, i, fake.numerify("############"),
         fake.bothify("?????####?").upper(),
         random.choice(["Verified", "Pending"]))
    )

    account_id = i
    cur.execute(
        "INSERT INTO accounts VALUES (?, ?, ?, ?, ?)",
        (account_id, i, fake.numerify("################"),
         random.choice(["Savings", "Current"]),
         round(random.uniform(1000, 500000), 2))
    )

    cur.execute(
        "INSERT INTO cards VALUES (?, ?, ?, ?, ?)",
        (i, account_id, fake.numerify("################"),
         fake.future_date().isoformat(),
         random.choice(["Debit", "Credit"]))
    )

    cur.execute(
        "INSERT INTO support_tickets VALUES (?, ?, ?, ?, ?)",
        (i, i, random.choice(["Account issue", "Card issue", "Payment issue"]),
         fake.sentence(), random.choice(["Open", "Closed", "In Progress"]))
    )

# Generate 100,000 transactions in batches
batch = []
start_date = datetime.now() - timedelta(days=365)

for i in range(1, 100001):
    batch.append((
        i,
        random.randint(1, 1000),
        round(random.uniform(10, 50000), 2),
        random.choice(["Credit", "Debit"]),
        fake.company(),
        (start_date + timedelta(
            seconds=random.randint(0, 365 * 24 * 60 * 60)
        )).isoformat()
    ))

    if len(batch) == 5000:
        cur.executemany(
            "INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?)",
            batch
        )
        batch.clear()

if batch:
    cur.executemany(
        "INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?)",
        batch
    )

# Login audit sample data
for i in range(1, 101):
    cur.execute(
        "INSERT INTO login_events VALUES (?, ?, ?, ?)",
        (i, random.randint(1, 20), fake.date_time().isoformat(),
         fake.ipv4())
    )

conn.commit()

print("PrivacyShield database created successfully!")
print("Tables: 9")
print("Customers: 1,000")
print("Transactions: 100,000")

conn.close()
