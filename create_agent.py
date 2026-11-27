
from getpass import getpass
from backend.auth import create_agent

print("\n===== E-ROUTE: CREATE DELIVERY AGENT =====\n")

full_name = input("Enter agent full name: ").strip()
username = input("Choose agent username: ").strip()
phone = input("Enter agent phone number: ").strip()
password = getpass("Choose agent password: ")

if not full_name or not username or not password:
    print("Name, username and password are required.")

else:
    success, message = create_agent(
        full_name,
        username,
        password,
        phone
    )

    print("\n" + message)
