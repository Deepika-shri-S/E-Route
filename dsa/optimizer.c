
#include <stdio.h>
#include <stdlib.h>

#include "optimizer.h"
#include "dijkstra.h"

// Optimize the order of multiple delivery stops
int optimize_route(
    const Graph *graph,
    int warehouse,
    const int delivery_stops[],
    int stop_count,
    int route[],
    double *total_time
) {

    // Validate input
    if (graph == NULL ||
        route == NULL ||
        total_time == NULL ||
        stop_count < 0 ||
        stop_count > MAX_DELIVERIES ||
        warehouse < 0 ||
        warehouse >= graph->vertex_count ||
        (stop_count > 0 && delivery_stops == NULL)) {

        return 0;
    }

    int vertices = graph->vertex_count;

    int visited[MAX_VERTICES] = {0};

    double distance[MAX_VERTICES];
    int previous[MAX_VERTICES];

    // Validate delivery locations
    for (int i = 0; i < stop_count; i++) {

        int stop = delivery_stops[i];

        if (stop < 0 ||
            stop >= vertices ||
            stop == warehouse) {
            return 0;
        }

        // Duplicate delivery locations are not allowed
        for (int j = 0; j < i; j++) {

            if (delivery_stops[j] == stop) {
                return 0;
            }
        }
    }

    *total_time = 0.0;

    // Start at the warehouse
    route[0] = warehouse;

    int current = warehouse;

    // Select the nearest unvisited delivery stop
    for (int count = 0; count < stop_count; count++) {

        dijkstra(
            graph,
            current,
            distance,
            previous
        );

        int nearest = -1;
        double minimum_time = INF;

        for (int i = 0; i < stop_count; i++) {

            int stop = delivery_stops[i];

            if (!visited[i] &&
                distance[stop] < minimum_time) {

                minimum_time = distance[stop];
                nearest = i;
            }
        }

        // No reachable delivery location
        if (nearest == -1 || minimum_time >= INF) {
            return 0;
        }

        // Add selected delivery to route
        visited[nearest] = 1;

        current = delivery_stops[nearest];

        route[count + 1] = current;

        *total_time += minimum_time;
    }

    // Calculate return journey to warehouse
    dijkstra(
        graph,
        current,
        distance,
        previous
    );

    if (distance[warehouse] >= INF) {
        return 0;
    }

    *total_time += distance[warehouse];

    // Warehouse is always the final destination
    route[stop_count + 1] = warehouse;

    return 1;
}
