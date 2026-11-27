from backend.database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

print("\n--- EXISTING LOCATIONS ---")
cursor.execute("SELECT * FROM locations")
for row in cursor.fetchall():
    print(dict(row))

print("\n--- EXISTING ORDERS ---")
cursor.execute("""
    SELECT order_id, customer_name, delivery_address,
           latitude, longitude, location_id
    FROM orders
""")
for row in cursor.fetchall():
    print(dict(row))

connection.close()