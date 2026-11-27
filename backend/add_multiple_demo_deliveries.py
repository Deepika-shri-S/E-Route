
from backend.database import get_db_connection

deliveries = [
    (
        3,
        "Demo Delivery 3 - Gandhipuram",
        "Gandhipuram, Coimbatore",
        11.0180,
        76.9740
    ),
    (
        4,
        "Demo Delivery 4 - RS Puram",
        "RS Puram, Coimbatore",
        11.0100,
        76.9530
    ),
    (
        5,
        "Demo Delivery 5 - Peelamedu",
        "Peelamedu, Coimbatore",
        11.0240,
        77.0020
    ),
    (
        6,
        "Demo Delivery 6 - Saibaba Colony",
        "Saibaba Colony, Coimbatore",
        11.0200,
        76.9550
    ),
    (
        7,
        "Demo Delivery 7 - Race Course",
        "Race Course, Coimbatore",
        10.9990,
        76.9780
    )
]

connection = get_db_connection()
cursor = connection.cursor()

try:
    for order_id, name, address, latitude, longitude in deliveries:

        cursor.execute(
            "SELECT location_id FROM orders WHERE order_id = ?",
            (order_id,)
        )

        order = cursor.fetchone()

        if order is None:
            print(f"Order {order_id} not found. Skipping.")
            continue

        if order["location_id"] is not None:
            print(f"Order {order_id} already has a location. Skipping.")
            continue

        cursor.execute("""
            INSERT INTO locations (
                location_name,
                address,
                latitude,
                longitude,
                location_type
            )
            VALUES (?, ?, ?, ?, 'Delivery')
        """, (name, address, latitude, longitude))

        location_id = cursor.lastrowid

        cursor.execute("""
            UPDATE orders
            SET location_id = ?,
                latitude = ?,
                longitude = ?
            WHERE order_id = ?
        """, (
            location_id,
            latitude,
            longitude,
            order_id
        ))

        print(
            f"Order {order_id} linked to location {location_id}: {name}"
        )

    connection.commit()
    print("\nAll demo delivery locations processed successfully!")

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
