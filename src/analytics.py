
from sqlalchemy import text
from src.database import engine


def get_security_statistics():

    queries = {
        "customers": "SELECT COUNT(*) FROM customers",
        "transactions": "SELECT COUNT(*) FROM transactions",
        "employees": "SELECT COUNT(*) FROM app_users",
        "audit_events": "SELECT COUNT(*) FROM audit_logs"
    }

    statistics = {}

    with engine.connect() as conn:

        for name, query in queries.items():

            result = conn.execute(text(query)).scalar()

            statistics[name] = result or 0

    return statistics


def get_recent_activity(limit=10):

    query = text("""
        SELECT
            employee_name,
            role,
            action,
            table_name,
            status,
            timestamp
        FROM audit_logs
        ORDER BY log_id DESC
        LIMIT :limit
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {"limit": limit}
        )

        return [
            dict(row)
            for row in result.mappings()
        ]
