
import os
import sqlite3
from pathlib import Path

from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Integer, Text, Float, ForeignKey, inspect, text
)

ROOT = Path(__file__).resolve().parent.parent
SQLITE_PATH = ROOT / "data" / "privacyshield.db"

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL or not DATABASE_URL.startswith("postgresql"):
    raise RuntimeError("Set DATABASE_URL to your PostgreSQL connection first.")

engine = create_engine(DATABASE_URL)
metadata = MetaData()

# Define all tables and relationships.
branches = Table(
    "branches", metadata,
    Column("branch_id", Integer, primary_key=True),
    Column("branch_name", Text),
    Column("city", Text)
)

employees = Table(
    "employees", metadata,
    Column("employee_id", Integer, primary_key=True),
    Column("employee_name", Text),
    Column("role", Text),
    Column("branch_id", Integer, ForeignKey("branches.branch_id"))
)

customers = Table(
    "customers", metadata,
    Column("customer_id", Integer, primary_key=True),
    Column("full_name", Text),
    Column("email", Text),
    Column("phone", Text),
    Column("date_of_birth", Text),
    Column("address", Text),
    Column("branch_id", Integer, ForeignKey("branches.branch_id"))
)

kyc = Table(
    "kyc", metadata,
    Column("kyc_id", Integer, primary_key=True),
    Column("customer_id", Integer, ForeignKey("customers.customer_id")),
    Column("aadhaar_number", Text),
    Column("pan_number", Text),
    Column("verification_status", Text)
)

accounts = Table(
    "accounts", metadata,
    Column("account_id", Integer, primary_key=True),
    Column("customer_id", Integer, ForeignKey("customers.customer_id")),
    Column("account_number", Text),
    Column("account_type", Text),
    Column("balance", Float)
)

cards = Table(
    "cards", metadata,
    Column("card_id", Integer, primary_key=True),
    Column("account_id", Integer, ForeignKey("accounts.account_id")),
    Column("card_number", Text),
    Column("expiry_date", Text),
    Column("card_type", Text)
)

transactions = Table(
    "transactions", metadata,
    Column("transaction_id", Integer, primary_key=True),
    Column("account_id", Integer, ForeignKey("accounts.account_id")),
    Column("amount", Float),
    Column("transaction_type", Text),
    Column("merchant", Text),
    Column("transaction_date", Text)
)

support_tickets = Table(
    "support_tickets", metadata,
    Column("ticket_id", Integer, primary_key=True),
    Column("customer_id", Integer, ForeignKey("customers.customer_id")),
    Column("issue", Text),
    Column("description", Text),
    Column("status", Text)
)

login_events = Table(
    "login_events", metadata,
    Column("event_id", Integer, primary_key=True),
    Column("employee_id", Integer, ForeignKey("employees.employee_id")),
    Column("login_time", Text),
    Column("ip_address", Text)
)

audit_logs = Table(
    "audit_logs", metadata,
    Column("log_id", Integer, primary_key=True, autoincrement=True),
    Column("employee_name", Text, nullable=False),
    Column("role", Text, nullable=False),
    Column("action", Text, nullable=False),
    Column("table_name", Text, nullable=False),
    Column("status", Text, nullable=False),
    Column("timestamp", Text, nullable=False)
)

TABLES = [
    branches, employees, customers, kyc, accounts,
    cards, transactions, support_tickets, login_events,
    audit_logs
]

# Primary key columns for resetting PostgreSQL sequences.
PRIMARY_KEYS = {
    "branches": "branch_id",
    "employees": "employee_id",
    "customers": "customer_id",
    "kyc": "kyc_id",
    "accounts": "account_id",
    "cards": "card_id",
    "transactions": "transaction_id",
    "support_tickets": "ticket_id",
    "login_events": "event_id",
    "audit_logs": "log_id"
}

def migrate():
    if not SQLITE_PATH.exists():
        raise FileNotFoundError(SQLITE_PATH)

    with sqlite3.connect(SQLITE_PATH) as source:
        source.row_factory = sqlite3.Row

        source_tables = {
            row[0] for row in source.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        missing = {table.name for table in TABLES} - source_tables
        if missing:
            raise RuntimeError(f"Missing SQLite tables: {missing}")

        # Refuse to overwrite or duplicate existing PostgreSQL data.
        existing = set(inspect(engine).get_table_names())
        if existing:
            raise RuntimeError(
                f"PostgreSQL already contains tables: {existing}. "
                "Migration stopped to protect existing data."
            )

        metadata.create_all(engine)

        with engine.begin() as destination:
            for table in TABLES:
                rows = source.execute(
                    f'SELECT * FROM "{table.name}"'
                ).fetchall()

                records = [dict(row) for row in rows]

                for start in range(0, len(records), 1000):
                    destination.execute(
                        table.insert(),
                        records[start:start + 1000]
                    )

                print(f"{table.name}: {len(records)} records migrated")

            # Reset auto-generated ID sequences after explicit ID inserts.
            for table_name, pk in PRIMARY_KEYS.items():
                destination.execute(text(f"""
                    SELECT setval(
                        pg_get_serial_sequence('{table_name}', '{pk}'),
                        COALESCE((SELECT MAX({pk}) FROM {table_name}), 1),
                        EXISTS (SELECT 1 FROM {table_name})
                    )
                """))

    print("\nMigration completed successfully!")

if __name__ == "__main__":
    migrate()
