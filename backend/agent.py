
from backend.database import get_db_connection


# =========================================
# GET AGENT DELIVERIES
# =========================================

def get_agent_deliveries(agent_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                o.order_id,
                o.customer_name,
                o.customer_phone,
                o.delivery_address,
                o.order_amount,
                o.order_status,
                ass.assignment_id
            FROM assignments ass
            JOIN orders o ON ass.order_id = o.order_id
            WHERE ass.agent_id = ?
              AND o.order_status IN ('Pending', 'In Progress')
            ORDER BY ass.assignment_id DESC
        """, (agent_id,))

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# GET AGENT DELIVERY HISTORY
# =========================================

def get_agent_history(agent_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                o.order_id,
                o.customer_name,
                o.delivery_address,
                o.order_status,
                ass.assignment_id
            FROM assignments ass
            JOIN orders o ON ass.order_id = o.order_id
            WHERE ass.agent_id = ?
              AND o.order_status IN ('Delivered', 'Cancelled')
            ORDER BY ass.assignment_id DESC
        """, (agent_id,))

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================
# GET AGENT DASHBOARD STATISTICS
# =========================================

def get_agent_stats(agent_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_deliveries,

                SUM(CASE
                    WHEN o.order_status = 'Delivered' THEN 1
                    ELSE 0
                END) AS completed_deliveries,

                SUM(CASE
                    WHEN o.order_status IN ('Pending', 'In Progress') THEN 1
                    ELSE 0
                END) AS pending_deliveries

            FROM assignments ass
            JOIN orders o ON ass.order_id = o.order_id
            WHERE ass.agent_id = ?
        """, (agent_id,))

        return cursor.fetchone()

    finally:
        connection.close()


# =========================================
# UPDATE DELIVERY STATUS
# =========================================

def update_delivery_status(agent_id, order_id, new_status, remarks=None):

    allowed_statuses = ['In Progress', 'Delivered', 'Cancelled']

    if new_status not in allowed_statuses:
        return False, "Invalid delivery status."

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Verify that this order belongs to this agent
        cursor.execute("""
            SELECT o.order_status
            FROM orders o
            JOIN assignments ass ON o.order_id = ass.order_id
            WHERE o.order_id = ?
              AND ass.agent_id = ?
        """, (order_id, agent_id))

        order = cursor.fetchone()

        if order is None:
            return False, "Order not assigned to this agent."

        current_status = order['order_status']

        if current_status not in ['Pending', 'In Progress']:
            return False, "This order cannot be updated."

        if current_status == new_status:
            return False, "Order already has this status."

        # Update order status
        cursor.execute("""
            UPDATE orders
            SET order_status = ?
            WHERE order_id = ?
        """, (new_status, order_id))

        # Record status change in delivery history
        cursor.execute("""
            INSERT INTO delivery_history (
                order_id,
                agent_id,
                session_id,
                status,
                remarks
            )
            VALUES (?, ?, NULL, ?, ?)
        """, (order_id, agent_id, new_status, remarks))

        connection.commit()

        return True, "Delivery status updated successfully!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()
