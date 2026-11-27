
#ifndef GRAPH_H
#define GRAPH_H

#define MAX_VERTICES 100

// Represents one road connecting two locations
typedef struct EdgeNode {
    int destination;
    double travel_time;
    double distance_km;
    struct EdgeNode *next;
} EdgeNode;

// Represents the complete road network
typedef struct Graph {
    int vertex_count;
    EdgeNode *head[MAX_VERTICES];
} Graph;

// Graph operations
void initialize_graph(Graph *graph, int vertices);

int add_edge(
    Graph *graph,
    int source,
    int destination,
    double travel_time,
    double distance_km
);

void print_graph(const Graph *graph);

void free_graph(Graph *graph);

#endif
