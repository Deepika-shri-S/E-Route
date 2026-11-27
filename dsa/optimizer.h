
#ifndef OPTIMIZER_H
#define OPTIMIZER_H

#include "graph.h"

#define MAX_DELIVERIES 50

/*
    Finds an efficient visiting order for multiple
    delivery locations.

    route[] contains:
    Warehouse -> Delivery stops -> Warehouse

    Returns:
    1 = Successful optimization
    0 = Invalid input or unreachable location
*/

int optimize_route(
    const Graph *graph,
    int warehouse,
    const int delivery_stops[],
    int stop_count,
    int route[],
    double *total_time
);

#endif
