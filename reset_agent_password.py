
from getpass import getpass
from werkzeug.security import generate_password_hash
from backend.database import get_db_connection

print("\n===== E-ROUTE: RESET AGENT PASSWORD =====\n")

username = input("Enter your Agent username: ").strip()
new_password = getpass("Enter your new password: ")
confirm_password = getpass("Confirm your new password: ")

if not username or not new_password:
    print("\nUsername and password are required.")

elif new_password != confirm_password:
    print("\nPasswords do not match.")

else:
    connection = get_db_connection()

    try:
        agent = connection.execute(
            "SELECT agent_id FROM agents WHERE username = ?",
            (username,)
        ).fetchone()

        if agent is None:
            print("\nAgent account not found.")
        else:
            password_hash = generate_password_hash(new_password)

            connection.execute(
                "UPDATE agents SET password_hash = ? WHERE username = ?",
                (password_hash, username)
            )
            connection.commit()
            print("\nAgent password reset successfully!")

    finally:
        connection.close()

