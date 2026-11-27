
from backend.database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

# Simulated two-way road connections.
# Format: (source, destination, travel_time_minutes, distance_km)

roads = [
    # Warehouse connections
    (1, 2, 8.0, 2.5),
    (1, 3, 10.0, 3.0),
    (1, 4, 7.0, 2.0),
    (1, 5, 15.0, 5.0),
    (1, 6, 9.0, 2.8),
    (1, 7, 6.0, 1.8),
    (1, 8, 6.0, 1.8),

    # Connections from Delivery 1
    (2, 3, 5.0, 1.5),
    (2, 4, 7.0, 2.0),
    (2, 5, 12.0, 4.0),
    (2, 6, 6.0, 1.8),
    (2, 7, 8.0, 2.5),
    (2, 8, 8.0, 2.5),

    # Connections from Delivery 2
    (3, 4, 9.0, 3.0),
    (3, 5, 10.0, 3.5),
    (3, 6, 7.0, 2.2),
    (3, 7, 9.0, 3.0),
    (3, 8, 9.0, 3.0),

    # Connections from Delivery 3
    (4, 5, 14.0, 4.5),
    (4, 6, 5.0, 1.5),
    (4, 7, 6.0, 1.8),
    (4, 8, 6.0, 1.8),

    # Connections from Delivery 4
    (5, 6, 11.0, 3.5),
    (5, 7, 13.0, 4.2),
    (5, 8, 13.0, 4.2),

    # Connections from Delivery 5
    (6, 7, 8.0, 2.5),
    (6, 8, 8.0, 2.5),

    # Connection between Delivery 6 and Delivery 7
    (7, 8, 5.0, 1.5)
]

try:
    for source, destination, travel_time, distance in roads:

        # Insert both directions for every road
        for start, end in [
            (source, destination),
            (destination, source)
        ]:

            cursor.execute("""
                INSERT INTO road_connections (
                    source_location_id,
                    destination_location_id,
                    travel_time,
                    distance_km
                )
                VALUES (?, ?, ?, ?)

                ON CONFLICT(
                    source_location_id,
                    destination_location_id
                )
                DO UPDATE SET
                    travel_time = excluded.travel_time,
                    distance_km = excluded.distance_km
            """, (
                start,
                end,
                travel_time,
                distance
            ))

    connection.commit()

    print("Eight-location road network created successfully!")
    print("Total two-way roads:", len(roads))
    print("Total directed road connections:", len(roads) * 2)

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
