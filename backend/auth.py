
from werkzeug.security import generate_password_hash, check_password_hash
from backend.database import get_db_connection


def create_agent(full_name, username, password, phone=None):
    connection = get_db_connection()

    password_hash = generate_password_hash(password)

    try:
        connection.execute(
            """
            INSERT INTO agents
            (full_name, username, password_hash, phone)
            VALUES (?, ?, ?, ?)
            """,
            (full_name, username, password_hash, phone)
        )

        connection.commit()
        return True, "Agent account created successfully!"

    except Exception as error:
        return False, str(error)

    finally:
        connection.close()


def verify_agent(username, password):
    connection = get_db_connection()

    try:
        agent = connection.execute(
            """
            SELECT * FROM agents
            WHERE username = ? AND is_active = 1
            """,
            (username,)
        ).fetchone()

        if agent and check_password_hash(
            agent["password_hash"], password
        ):
            return dict(agent)

        return None

    finally:
        connection.close()

def create_admin(full_name, username, password):
    connection = get_db_connection()

    password_hash = generate_password_hash(password)

    try:
        connection.execute(
            """
            INSERT INTO admins (full_name, username, password_hash)
            VALUES (?, ?, ?)
            """,
            (full_name, username, password_hash)
        )

        connection.commit()
        return True, "Admin account created successfully!"

    except Exception as error:
        return False, str(error)

    finally:
        connection.close()


def verify_admin(username, password):
    connection = get_db_connection()

    try:
        admin = connection.execute(
            """
            SELECT * FROM admins
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):
            return dict(admin)

        return None

    finally:
        connection.close()
