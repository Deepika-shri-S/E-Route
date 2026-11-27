
#include <stdio.h>
#include "graph.h"
#include "dijkstra.h"
#include "optimizer.h"

int main(void)
{
    Graph graph;

    int vertex_count;
    int edge_count;
    int warehouse;
    int stop_count;

    int delivery_stops[MAX_DELIVERIES];
    int route[MAX_DELIVERIES + 2];

    double total_time = 0.0;

    // Read number of vertices and edges
    if (scanf("%d", &vertex_count) != 1 ||
        scanf("%d", &edge_count) != 1)
    {
        fprintf(stderr, "Invalid graph input.\n");
        return 1;
    }

    if (vertex_count <= 0 || vertex_count > MAX_VERTICES ||
        edge_count < 0)
    {
        fprintf(stderr, "Invalid graph size.\n");
        return 1;
    }

    initialize_graph(&graph, vertex_count);

    // Read road connections
    for (int i = 0; i < edge_count; i++)
    {
        int source;
        int destination;
        double travel_time;
        double distance_km;

        if (scanf("%d %d %lf %lf",
                  &source,
                  &destination,
                  &travel_time,
                  &distance_km) != 4)
        {
            fprintf(stderr, "Invalid road connection.\n");
            free_graph(&graph);
            return 1;
        }

        if (!add_edge(&graph, source, destination,
                      travel_time, distance_km))
        {
            fprintf(stderr, "Could not add road connection.\n");
            free_graph(&graph);
            return 1;
        }
    }

    // Read warehouse and delivery count
    if (scanf("%d %d", &warehouse, &stop_count) != 2)
    {
        fprintf(stderr, "Invalid delivery input.\n");
        free_graph(&graph);
        return 1;
    }

    if (stop_count <= 0 || stop_count > MAX_DELIVERIES)
    {
        fprintf(stderr, "Invalid delivery count.\n");
        free_graph(&graph);
        return 1;
    }

    // Read delivery locations
    for (int i = 0; i < stop_count; i++)
    {
        if (scanf("%d", &delivery_stops[i]) != 1)
        {
            fprintf(stderr, "Invalid delivery location.\n");
            free_graph(&graph);
            return 1;
        }
    }

    // Optimize route
    if (!optimize_route(
            &graph,
            warehouse,
            delivery_stops,
            stop_count,
            route,
            &total_time))
    {
        fprintf(stderr, "Route optimization failed.\n");
        free_graph(&graph);
        return 1;
    }

    // Machine-readable output for Python
    printf("ROUTE:");

    for (int i = 0; i < stop_count + 2; i++)
    {
        printf(" %d", route[i]);
    }

    printf("\nTOTAL_TIME: %.2f\n", total_time);

    free_graph(&graph);

    return 0;
}

