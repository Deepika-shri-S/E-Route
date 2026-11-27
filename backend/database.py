
import sqlite3
from config import Config


def get_db_connection():
    connection = sqlite3.connect(Config.DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_db_connection()
    cursor = connection.cursor()

    # 1. AGENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            agent_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            phone TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. ADMINS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 3. ORDERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT,
            delivery_address TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            order_amount REAL DEFAULT 0,
            order_status TEXT DEFAULT 'Pending'
                CHECK(order_status IN (
                    'Pending',
                    'In Progress',
                    'Delivered',
                    'Cancelled'
                )),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 4. ASSIGNMENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            agent_id INTEGER NOT NULL,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),

            FOREIGN KEY (agent_id)
                REFERENCES agents(agent_id),

            UNIQUE(order_id)
        )
    """)

    # 5. DELIVERY SESSIONS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS delivery_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id INTEGER NOT NULL,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP,
            session_status TEXT DEFAULT 'Active'
                CHECK(session_status IN (
                    'Active',
                    'Completed'
                )),

            FOREIGN KEY (agent_id)
                REFERENCES agents(agent_id)
        )
    """)

    # 6. DELIVERY HISTORY TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS delivery_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            agent_id INTEGER NOT NULL,
            session_id INTEGER,
            status TEXT NOT NULL,
            remarks TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),

            FOREIGN KEY (agent_id)
                REFERENCES agents(agent_id),

            FOREIGN KEY (session_id)
                REFERENCES delivery_sessions(session_id)
        )
    """)

    # 7. LOCATIONS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            location_id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_name TEXT NOT NULL,
            address TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            location_type TEXT NOT NULL
                CHECK(location_type IN (
                    'Warehouse',
                    'Delivery'
                ))
        )
    """)

    connection.commit()
    connection.close()

    print("All seven database tables are ready!")

def get_dashboard_stats():

    connection = get_db_connection()
    cursor = connection.cursor()

    # Count total orders
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM orders
    """)
    total_orders = cursor.fetchone()["total"]

    # Count pending orders
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM orders
        WHERE order_status = 'Pending'
    """)
    pending_orders = cursor.fetchone()["total"]

    # Count delivered orders
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM orders
        WHERE order_status = 'Delivered'
    """)
    delivered_orders = cursor.fetchone()["total"]

    # Count active deliveries
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM orders
        WHERE order_status = 'In Progress'
    """)
    active_deliveries = cursor.fetchone()["total"]

    connection.close()

    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "delivered_orders": delivered_orders,
        "active_deliveries": active_deliveries
    }

def get_recent_orders(limit=5):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            order_id,
            customer_name,
            delivery_address,
            order_amount,
            order_status
        FROM orders
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,))

    orders = cursor.fetchall()

    connection.close()

    return orders
