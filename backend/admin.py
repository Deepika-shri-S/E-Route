
from backend.database import get_db_connection


# =========================================
# CREATE NEW ORDER
# =========================================

def create_order(customer_name, phone, address, amount):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO orders (
                customer_name,
                customer_phone,
                delivery_address,
                order_amount,
                order_status
            )
            VALUES (?, ?, ?, ?, 'Pending')
        """, (customer_name, phone, address, amount))

        connection.commit()
        return True, "Order created successfully!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# =========================================
# GET ALL ORDERS
# =========================================

def get_all_orders():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                o.*,
                a.agent_id,
                a.full_name AS agent_name
            FROM orders o
            LEFT JOIN assignments ass
                ON o.order_id = ass.order_id
            LEFT JOIN agents a
                ON ass.agent_id = a.agent_id
            ORDER BY o.order_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# GET UNASSIGNED PENDING ORDERS
# =========================================

def get_unassigned_orders():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT o.*
            FROM orders o
            LEFT JOIN assignments ass
                ON o.order_id = ass.order_id
            WHERE o.order_status = 'Pending'
              AND ass.order_id IS NULL
            ORDER BY o.order_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# GET ALL ACTIVE AGENTS
# =========================================

def get_all_agents():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                agent_id,
                full_name,
                username,
                phone
            FROM agents
            WHERE is_active = 1
            ORDER BY full_name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# ASSIGN ORDER TO AN AGENT
# =========================================

def assign_order(order_id, agent_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Check whether order exists and is pending
        cursor.execute("""
            SELECT order_id
            FROM orders
            WHERE order_id = ?
              AND order_status = 'Pending'
        """, (order_id,))

        order = cursor.fetchone()

        if not order:
            return False, "Order not found or is not pending."

        # Check whether agent exists and is active
        cursor.execute("""
            SELECT agent_id
            FROM agents
            WHERE agent_id = ?
              AND is_active = 1
        """, (agent_id,))

        agent = cursor.fetchone()

        if not agent:
            return False, "Selected delivery agent is unavailable."

        # Check whether order is already assigned
        cursor.execute("""
            SELECT assignment_id
            FROM assignments
            WHERE order_id = ?
        """, (order_id,))

        existing_assignment = cursor.fetchone()

        if existing_assignment:
            return False, "This order is already assigned."

        # Create assignment
        cursor.execute("""
            INSERT INTO assignments (
                order_id,
                agent_id
            )
            VALUES (?, ?)
        """, (order_id, agent_id))

        connection.commit()

        return True, "Order assigned successfully!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# =========================================
# DELIVERY MONITORING
# =========================================

def get_monitor_data():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                ass.assignment_id,
                ass.order_id,
                ass.agent_id,
                o.customer_name,
                o.delivery_address,
                o.order_status,
                a.full_name AS agent_name
            FROM assignments ass
            JOIN orders o
                ON ass.order_id = o.order_id
            JOIN agents a
                ON ass.agent_id = a.agent_id
            ORDER BY ass.assignment_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# REPORT DATA
# =========================================

def get_report_data():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_orders,
                SUM(CASE
                    WHEN order_status = 'Pending' THEN 1
                    ELSE 0
                END) AS pending_orders,
                SUM(CASE
                    WHEN order_status = 'Delivered' THEN 1
                    ELSE 0
                END) AS delivered_orders,
                SUM(CASE
                    WHEN order_status = 'Cancelled' THEN 1
                    ELSE 0
                END) AS cancelled_orders
            FROM orders
        """)

        order_stats = cursor.fetchone()

        cursor.execute("""
            SELECT
                a.agent_id,
                a.full_name,
                COUNT(ass.assignment_id) AS assigned_orders
            FROM agents a
            LEFT JOIN assignments ass
                ON a.agent_id = ass.agent_id
            GROUP BY a.agent_id, a.full_name
            ORDER BY a.full_name
        """)

        agent_stats = cursor.fetchall()

        return {
            "order_stats": order_stats,
            "agent_stats": agent_stats
        }

    finally:
        connection.close()
