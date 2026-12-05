
import os
from pathlib import Path
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent

# SQLite is the default database.
# PostgreSQL can be selected using the DATABASE_URL environment variable.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{ROOT / 'data' / 'privacyshield.db'}"
)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)


def get_connection():
    return engine.connect()


def get_customer_data(limit=10):
    query = text("""
        SELECT
            c.customer_id,
            c.full_name,
            c.email,
            c.phone,
            c.date_of_birth,
            c.address,
            k.aadhaar_number,
            k.pan_number,
            a.account_number,
            a.balance
        FROM customers c
        JOIN kyc k ON c.customer_id = k.customer_id
        JOIN accounts a ON c.customer_id = a.customer_id
        LIMIT :limit
    """)

    with engine.connect() as conn:
        result = conn.execute(query, {"limit": limit})
        return [dict(row) for row in result.mappings()]


if __name__ == "__main__":
    records = get_customer_data()

    print("Database connection successful!")
    print("Database:", DATABASE_URL.split("://")[0])
    print("Records fetched:", len(records))

    for record in records[:2]:
        print(record)
