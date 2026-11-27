
#include <stdio.h>
#include <stdlib.h>

#include "dijkstra.h"

// Dijkstra's shortest-time algorithm
void dijkstra(
    const Graph *graph,
    int source,
    double distance[],
    int previous[]
) {

    if (graph == NULL ||
        distance == NULL ||
        previous == NULL ||
        source < 0 ||
        source >= graph->vertex_count) {

        return;
    }

    int vertices = graph->vertex_count;

    int visited[MAX_VERTICES] = {0};

    // Initialize all locations
    for (int i = 0; i < vertices; i++) {
        distance[i] = INF;
        previous[i] = -1;
    }

    // Starting location
    distance[source] = 0;

    // Process every vertex
    for (int count = 0; count < vertices; count++) {

        double minimum = INF;
        int current = -1;

        // Find the unvisited vertex with minimum time
        for (int i = 0; i < vertices; i++) {

            if (!visited[i] && distance[i] < minimum) {
                minimum = distance[i];
                current = i;
            }
        }

        // Stop if remaining locations are unreachable
        if (current == -1) {
            break;
        }

        visited[current] = 1;

        // Examine all connected roads
        EdgeNode *edge = graph->head[current];

        while (edge != NULL) {

            int neighbour = edge->destination;

            if (neighbour >= 0 &&
                neighbour < vertices &&
                !visited[neighbour]) {

                double new_time =
                    distance[current] + edge->travel_time;

                // Update if a faster path is found
                if (new_time < distance[neighbour]) {

                    distance[neighbour] = new_time;

                    previous[neighbour] = current;
                }
            }

            edge = edge->next;
        }
    }
}

// Helper function to print path in correct order
static void print_path_recursive(
    int previous[],
    int destination
) {

    if (previous[destination] != -1) {

        print_path_recursive(
            previous,
            previous[destination]
        );

        printf(" -> ");
    }

    printf("%d", destination);
}

// Display shortest path
void print_shortest_path(
    int previous[],
    int destination
) {

    if (previous == NULL ||
        destination < 0 ||
        destination >= MAX_VERTICES) {

        printf("Invalid destination.\n");
        return;
    }

    printf("Shortest Path: ");

    print_path_recursive(previous, destination);

    printf("\n");
}
