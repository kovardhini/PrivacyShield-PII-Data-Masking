from src.database import get_customer_data
from src.privacyshield import protect_record

def get_protected_customers(role, limit=5):
    """
    Fetch customer records and apply role-based masking
    before returning any data to the caller.
    """

    raw_records = get_customer_data(limit)

    protected_records = []

    for record in raw_records:
        protected = protect_record(record, role)
        protected_records.append(protected)

    return protected_records


if __name__ == "__main__":

    roles = [
        "Support Staff",
        "Analyst",
        "Auditor",
        "Admin"
    ]

    for role in roles:
        print("\n" + "=" * 50)
        print("CURRENT ROLE:", role)
        print("=" * 50)

        customers = get_protected_customers(role, limit=2)

        for customer in customers:
            for field, value in customer.items():
                print(f"{field}: {value}")

            print("-" * 30)
