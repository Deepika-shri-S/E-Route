
from backend.database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

try:
    cursor.execute("""
        SELECT location_id
        FROM locations
        WHERE location_name = ?
    """, ("Demo Warehouse - Coimbatore Junction",))

    existing = cursor.fetchone()

    if existing:
        print("Demo warehouse already exists.")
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
            "Demo Warehouse - Coimbatore Junction",
            "State Bank Road, Coimbatore, Tamil Nadu 641018",
            10.996365,
            76.967222,
            "Warehouse"
        ))

        connection.commit()
        print("Demo warehouse added successfully!")

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
