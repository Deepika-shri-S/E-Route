
from backend.database import get_db_connection


def migrate_database():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Check whether location_id already exists
        cursor.execute("PRAGMA table_info(orders)")
        columns = [
            column["name"]
            for column in cursor.fetchall()
        ]

        # Add a location reference to orders
        if "location_id" not in columns:

            cursor.execute("""
                ALTER TABLE orders
                ADD COLUMN location_id INTEGER
                REFERENCES locations(location_id)
            """)

            print("Added location_id to orders.")

        else:
            print("orders.location_id already exists.")

        # Create road connections table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS road_connections (

                road_id INTEGER PRIMARY KEY AUTOINCREMENT,

                source_location_id INTEGER NOT NULL,

                destination_location_id INTEGER NOT NULL,

                travel_time REAL NOT NULL
                    CHECK(travel_time >= 0),

                distance_km REAL NOT NULL
                    CHECK(distance_km >= 0),

                FOREIGN KEY (source_location_id)
                    REFERENCES locations(location_id),

                FOREIGN KEY (destination_location_id)
                    REFERENCES locations(location_id),

                UNIQUE (
                    source_location_id,
                    destination_location_id
                ),

                CHECK (
                    source_location_id != destination_location_id
                )
            )
        """)

        connection.commit()

        print("Road connections table is ready!")
        print("Database migration completed successfully.")

    except Exception as error:

        connection.rollback()

        print("Migration failed:", error)

    finally:

        connection.close()


if __name__ == "__main__":
    migrate_database()
