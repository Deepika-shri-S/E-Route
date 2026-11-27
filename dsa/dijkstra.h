
#ifndef DIJKSTRA_H
#define DIJKSTRA_H

#include "graph.h"

#define INF 1000000000.0

// Finds the minimum travel time from a source
// location to every other location.
void dijkstra(
    const Graph *graph,
    int source,
    double distance[],
    int previous[]
);

// Prints the path between two locations
void print_shortest_path(
    int previous[],
    int destination
);

#endif
