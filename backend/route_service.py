
import os
import subprocess

from backend.database import get_db_connection


# =====================================
# FILE PATH CONFIGURATION
# =====================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

C_PROGRAM = os.path.join(
    BASE_DIR,
    "dsa",
    "route_engine.exe"
)


# =====================================
# ROUTE OPTIMIZATION
# =====================================

def optimize_delivery_route(agent_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # ---------------------------------
        # 1. FIND WAREHOUSE
        # ---------------------------------

        cursor.execute("""
            SELECT
                location_id,
                location_name,
                address,
                latitude,
                longitude
            FROM locations
            WHERE location_type = 'Warehouse'
            LIMIT 1
        """)

        warehouse = cursor.fetchone()

        if not warehouse:
            return {
                "success": False,
                "message": "Warehouse location not found."
            }

        warehouse_id = warehouse["location_id"]


        # ---------------------------------
        # 2. FIND AGENT DELIVERIES
        # ---------------------------------

        cursor.execute("""
            SELECT DISTINCT
                l.location_id,
                l.location_name,
                l.address,
                l.latitude,
                l.longitude
            FROM orders o
            JOIN assignments a
                ON o.order_id = a.order_id
            JOIN locations l
                ON o.location_id = l.location_id
            WHERE a.agent_id = ?
              AND o.order_status IN ('Pending', 'In Progress')
        """, (agent_id,))

        deliveries = cursor.fetchall()

        if not deliveries:
            return {
                "success": False,
                "message": "No pending deliveries assigned to this agent."
            }


        # ---------------------------------
        # 3. GET ORDER IDS FOR EACH LOCATION
        # ---------------------------------

        delivery_order_ids = {}

        for delivery in deliveries:

            location_id = delivery["location_id"]

            cursor.execute("""
                SELECT order_id
                FROM orders
                WHERE location_id = ?
                  AND order_status IN ('Pending', 'In Progress')
                  AND order_id IN (
                      SELECT order_id
                      FROM assignments
                      WHERE agent_id = ?
                  )
            """, (location_id, agent_id))

            delivery_order_ids[location_id] = [
                row["order_id"]
                for row in cursor.fetchall()
            ]


        # ---------------------------------
        # 4. READ ROAD CONNECTIONS
        # ---------------------------------

        cursor.execute("""
            SELECT
                source_location_id,
                destination_location_id,
                travel_time,
                distance_km
            FROM road_connections
        """)

        roads = cursor.fetchall()

        if not roads:
            return {
                "success": False,
                "message": "No road connections found."
            }


        # ---------------------------------
        # 5. GET ALL LOCATION DETAILS
        # ---------------------------------

        cursor.execute("""
            SELECT
                location_id,
                location_name,
                address,
                latitude,
                longitude,
                location_type
            FROM locations
        """)

        all_locations = cursor.fetchall()

        location_details = {
            location["location_id"]: dict(location)
            for location in all_locations
        }


        # ---------------------------------
        # 6. CREATE DATABASE ID TO C ID MAP
        # ---------------------------------

        location_ids = [warehouse_id]

        # Add delivery locations
        for delivery in deliveries:

            location_id = delivery["location_id"]

            if location_id not in location_ids:
                location_ids.append(location_id)

        # Add road connection locations
        for road in roads:

            source_id = road["source_location_id"]
            destination_id = road["destination_location_id"]

            if source_id not in location_ids:
                location_ids.append(source_id)

            if destination_id not in location_ids:
                location_ids.append(destination_id)


        # Validate location information
        for location_id in location_ids:

            if location_id not in location_details:
                return {
                    "success": False,
                    "message": (
                        f"Location details missing for ID {location_id}."
                    )
                }

        # C program supports a maximum of 100 vertices
        if len(location_ids) > 100:
            return {
                "success": False,
                "message": "Route graph exceeds the 100-location limit."
            }

        vertex_map = {
            location_id: index
            for index, location_id in enumerate(location_ids)
        }


        # ---------------------------------
        # 7. PREPARE INPUT FOR C PROGRAM
        # ---------------------------------

        graph_lines = [
            str(len(location_ids)),
            str(len(roads))
        ]

        for road in roads:

            source = vertex_map[
                road["source_location_id"]
            ]

            destination = vertex_map[
                road["destination_location_id"]
            ]

            travel_time = float(road["travel_time"])
            distance = float(road["distance_km"])

            if travel_time < 0 or distance < 0:
                return {
                    "success": False,
                    "message": "Road values cannot be negative."
                }

            graph_lines.append(
                f"{source} {destination} "
                f"{travel_time} {distance}"
            )


        # Warehouse vertex
        warehouse_vertex = vertex_map[warehouse_id]


        # Delivery vertices
        delivery_vertices = [
            vertex_map[delivery["location_id"]]
            for delivery in deliveries
        ]

        graph_lines.append(
            f"{warehouse_vertex} {len(delivery_vertices)}"
        )

        graph_lines.append(
            " ".join(map(str, delivery_vertices))
        )


        # ---------------------------------
        # 8. CHECK C EXECUTABLE
        # ---------------------------------

        if not os.path.exists(C_PROGRAM):

            return {
                "success": False,
                "message": (
                    "C route engine executable not found. "
                    "Compile it first."
                )
            }


        # ---------------------------------
        # 9. EXECUTE C ROUTE OPTIMIZER
        # ---------------------------------

        result = subprocess.run(
            [C_PROGRAM],
            input="\n".join(graph_lines) + "\n",
            text=True,
            capture_output=True,
            timeout=10
        )

        if result.returncode != 0:

            return {
                "success": False,
                "message": "C route engine failed.",
                "error": result.stderr.strip()
            }


        # ---------------------------------
        # 10. READ C PROGRAM OUTPUT
        # ---------------------------------

        output_lines = result.stdout.strip().splitlines()

        route_vertices = None
        total_time = None

        for line in output_lines:

            if line.startswith("ROUTE:"):

                route_text = line.replace(
                    "ROUTE:", "", 1
                ).strip()

                route_vertices = [
                    int(vertex)
                    for vertex in route_text.split()
                ]

            elif line.startswith("TOTAL_TIME:"):

                time_text = line.replace(
                    "TOTAL_TIME:", "", 1
                ).strip()

                total_time = float(time_text)


        if route_vertices is None or total_time is None:

            return {
                "success": False,
                "message": "Invalid output received from C route engine.",
                "output": result.stdout
            }


        # ---------------------------------
        # 11. CONVERT C VERTICES TO LOCATIONS
        # ---------------------------------

        route = []

        for vertex in route_vertices:

            if vertex < 0 or vertex >= len(location_ids):

                return {
                    "success": False,
                    "message": "C route engine returned an invalid vertex."
                }

            location_id = location_ids[vertex]

            location = location_details[location_id]

            route_item = {
                "location_id": location_id,
                "location_name": location["location_name"],
                "address": location["address"],
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "location_type": location["location_type"],
                "order_ids": delivery_order_ids.get(
                    location_id, []
                )
            }

            route.append(route_item)


        # ---------------------------------
        # 12. FINAL RESPONSE
        # ---------------------------------

        return {
            "success": True,
            "message": "Route optimized successfully.",

            "agent_id": agent_id,

            "warehouse": {
                "location_id": warehouse["location_id"],
                "location_name": warehouse["location_name"],
                "address": warehouse["address"],
                "latitude": warehouse["latitude"],
                "longitude": warehouse["longitude"]
            },

            "route": route,

            "total_time": round(total_time, 2),

            "total_stops": len(deliveries),

            "output": result.stdout.strip()
        }


    # ---------------------------------
    # ERROR HANDLING
    # ---------------------------------

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "message": "Route optimization timed out."
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }

    finally:

        connection.close()
