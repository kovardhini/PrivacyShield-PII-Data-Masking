
from getpass import getpass
from src.auth import create_user, ALLOWED_ROLES

username = input("Enter employee username: ").strip()

print("\nAvailable roles:")
for index, role in enumerate(ALLOWED_ROLES[:-1], start=1):
    print(f"{index}. {role}")

choice = input("Select employee role (1-3): ").strip()

if choice not in ["1", "2", "3"]:
    print("Invalid role selection.")
else:
    role = ALLOWED_ROLES[int(choice) - 1]
    password = getpass("Create password (minimum 12 characters): ")
    confirm = getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match.")
    else:
        try:
            create_user(username, password, role)
            print(f"{role} account created successfully!")
        except ValueError as error:
            print("Error:", error)
