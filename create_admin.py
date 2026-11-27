
from getpass import getpass
from backend.auth import create_admin

print("Create E-Route Admin Account")

full_name = input("Enter admin name: ")
username = input("Choose admin username: ")
password = getpass("Choose admin password: ")

success, message = create_admin(
    full_name,
    username,
    password
)

print(message)
