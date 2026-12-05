
# PrivacyShield - Role-Based Access Control

ROLE_PERMISSIONS = {
    "Support Staff": {
        "full_name": "visible",
        "email": "masked",
        "phone": "partial",
        "date_of_birth": "masked",
        "address": "masked",
        "aadhaar_number": "masked",
        "pan_number": "masked",
        "account_number": "partial",
        "card_number": "partial",
        "balance": "hidden",
        "amount": "visible"
    },

    "Analyst": {
        "full_name": "masked",
        "email": "hidden",
        "phone": "hidden",
        "date_of_birth": "hidden",
        "address": "hidden",
        "aadhaar_number": "hidden",
        "pan_number": "hidden",
        "account_number": "masked",
        "card_number": "hidden",
        "balance": "visible",
        "amount": "visible"
    },

    "Auditor": {
        "full_name": "masked",
        "email": "partial",
        "phone": "partial",
        "date_of_birth": "masked",
        "address": "masked",
        "aadhaar_number": "partial",
        "pan_number": "partial",
        "account_number": "partial",
        "card_number": "partial",
        "balance": "visible",
        "amount": "visible"
    },

    "Admin": {
        "*": "visible"
    }
}


def get_permission(role, column):
    """Return the access permission for a role and column."""
    if role not in ROLE_PERMISSIONS:
        raise ValueError(f"Unknown role: {role}")

    permissions = ROLE_PERMISSIONS[role]

    if "*" in permissions:
        return permissions["*"]

    return permissions.get(column, "hidden")


def get_allowed_columns(role, columns):
    """Return columns permitted for a particular role."""
    if role not in ROLE_PERMISSIONS:
        raise ValueError(f"Unknown role: {role}")

    return [
        column for column in columns
        if get_permission(role, column) != "hidden"
    ]


if __name__ == "__main__":
    test_columns = [
        "full_name",
        "email",
        "phone",
        "aadhaar_number",
        "balance",
        "amount"
    ]

    for role in ROLE_PERMISSIONS:
        print(f"\nRole: {role}")
        for column in test_columns:
            print(f"{column}: {get_permission(role, column)}")
