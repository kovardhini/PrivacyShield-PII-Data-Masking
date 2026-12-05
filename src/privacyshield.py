
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.pii_detector import detect_pii_column
from src.rbac import get_permission
from src.masking import mask_value


def protect_record(record, role):
    """
    Detect sensitive fields, check role permissions,
    and return a dynamically masked record.
    """

    protected_record = {}

    for column, value in record.items():

        pii_type = detect_pii_column(column)

        if pii_type:
            permission = get_permission(role, column)
            protected_record[column] = mask_value(
                value, permission
            )
        else:
            permission = get_permission(role, column)

            if permission == "hidden":
                protected_record[column] = None
            else:
                protected_record[column] = value

    return protected_record


if __name__ == "__main__":

    customer = {
        "full_name": "Demo Customer",
        "email": "demo@example.com",
        "phone": "9876543210",
        "aadhaar_number": "123456789012",
        "pan_number": "ABCDE1234F",
        "balance": 45000,
        "amount": 2500
    }

    roles = [
        "Support Staff",
        "Analyst",
        "Auditor",
        "Admin"
    ]

    for role in roles:
        print("\nRole:", role)
        result = protect_record(customer, role)

        for field, value in result.items():
            print(f"{field}: {value}")
