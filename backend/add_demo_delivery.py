
from backend.database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

try:
    location_name = "Demo Delivery - Gandhipuram"

    latitude = 11.016523
    longitude = 76.969321

    cursor.execute("""
        SELECT location_id
        FROM locations
        WHERE location_name = ?
    """, (location_name,))

    existing = cursor.fetchone()

    if existing:
        location_id = existing["location_id"]
        print("Demo delivery location already exists.")

    else:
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
            location_name,
            "Approximate demo point near Gandhipuram Town Bus Stand, Coimbatore",
            latitude,
            longitude,
            "Delivery"
        ))

        location_id = cursor.lastrowid
        print("Demo delivery location added successfully!")

    cursor.execute("""
        UPDATE orders
        SET location_id = ?,
            latitude = ?,
            longitude = ?
        WHERE order_id = 1
    """, (location_id, latitude, longitude))

    if cursor.rowcount == 0:
        raise Exception("Order 1 was not found.")

    connection.commit()

    print("Order 1 linked to delivery location!")
    print("Location ID:", location_id)

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
