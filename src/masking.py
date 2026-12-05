import os
import hashlib
import hmac
from dotenv import load_dotenv

load_dotenv()


# Load the secret securely from an environment variable
SECRET_KEY = os.getenv("PRIVACYSHIELD_SECRET")


def mask_value(value, permission, secret_key=None):

    if value is None:
        return None

    value = str(value)

    if permission == "visible":
        return value

    elif permission == "hidden":
        return None

    elif permission == "masked":
        return "*" * len(value)

    elif permission == "partial":
        if len(value) <= 4:
            return "*" * len(value)

        return "*" * (len(value) - 4) + value[-4:]

    elif permission == "hashed":

        key = secret_key or SECRET_KEY

        if not key:
            raise ValueError(
                "PRIVACYSHIELD_SECRET is not configured"
            )

        return hmac.new(
            key.encode("utf-8"),
            value.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    else:
        raise ValueError(
            f"Unknown masking permission: {permission}"
        )
