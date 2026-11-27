
from backend.database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

try:
    # Create a demo delivery location
    cursor.execute("""
        INSERT INTO locations (
            location_name,
            address,
            latitude,
            longitude,
            location_type
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        "Demo Delivery 2",
        "Gandhipuram, Coimbatore",
        11.019000,
        76.971000,
        "Delivery"
    ))

    location_id = cursor.lastrowid

    # Connect the new location to Order 2
    cursor.execute("""
        UPDATE orders
        SET location_id = ?,
            latitude = ?,
            longitude = ?
        WHERE order_id = 2
    """, (
        location_id,
        11.019000,
        76.971000
    ))

    connection.commit()

    print("Second demo delivery location added successfully!")
    print("Order ID: 2")
    print("Location ID:", location_id)

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
