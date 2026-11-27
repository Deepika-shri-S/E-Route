
#include <stdio.h>
#include <stdlib.h>

#include "graph.h"

// Create an empty graph
void initialize_graph(Graph *graph, int vertices) {

    if (graph == NULL || vertices <= 0 ||
        vertices > MAX_VERTICES) {
        return;
    }

    graph->vertex_count = vertices;

    for (int i = 0; i < vertices; i++) {
        graph->head[i] = NULL;
    }
}

// Add a road between two locations
int add_edge(
    Graph *graph,
    int source,
    int destination,
    double travel_time,
    double distance_km
) {

    if (graph == NULL ||
        source < 0 ||
        destination < 0 ||
        source >= graph->vertex_count ||
        destination >= graph->vertex_count ||
        travel_time < 0 ||
        distance_km < 0) {

        return 0;
    }

    // Create edge from source to destination
    EdgeNode *new_edge = malloc(sizeof(EdgeNode));

    if (new_edge == NULL) {
        return 0;
    }

    new_edge->destination = destination;
    new_edge->travel_time = travel_time;
    new_edge->distance_km = distance_km;

    new_edge->next = graph->head[source];
    graph->head[source] = new_edge;

    // Create reverse edge because roads are bidirectional
    EdgeNode *reverse_edge = malloc(sizeof(EdgeNode));

    if (reverse_edge == NULL) {
        graph->head[source] = new_edge->next;
        free(new_edge);
        return 0;
    }

    reverse_edge->destination = source;
    reverse_edge->travel_time = travel_time;
    reverse_edge->distance_km = distance_km;

    reverse_edge->next = graph->head[destination];
    graph->head[destination] = reverse_edge;

    return 1;
}

// Display all roads in the graph
void print_graph(const Graph *graph) {

    if (graph == NULL) {
        return;
    }

    printf("\nRoad Network:\n");

    for (int i = 0; i < graph->vertex_count; i++) {

        printf("Location %d: ", i);

        EdgeNode *current = graph->head[i];

        while (current != NULL) {

            printf(
                " -> %d (Time: %.2f min, Distance: %.2f km)",
                current->destination,
                current->travel_time,
                current->distance_km
            );

            current = current->next;
        }

        printf("\n");
    }
}

// Release dynamically allocated memory
void free_graph(Graph *graph) {

    if (graph == NULL) {
        return;
    }

    for (int i = 0; i < graph->vertex_count; i++) {

        EdgeNode *current = graph->head[i];

        while (current != NULL) {

            EdgeNode *temp = current;
            current = current->next;

            free(temp);
        }

        graph->head[i] = NULL;
    }

    graph->vertex_count = 0;
}
