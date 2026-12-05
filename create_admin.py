
from getpass import getpass
from src.auth import create_user

username = input("Enter admin username: ").strip()
password = getpass("Create admin password (minimum 12 characters): ")
confirm = getpass("Confirm password: ")

if password != confirm:
    print("Passwords do not match.")
else:
    try:
        create_user(username, password, "Admin")
        print("Admin account created successfully!")
    except ValueError as error:
        print("Error:", error)
