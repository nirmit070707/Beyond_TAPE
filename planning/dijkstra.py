import heapq

def is_feasible(path_cost, path_time, path_risk, path_reward, constraints, is_final=False):
    """
    Checks if a partial or full path satisfies the hard constraints.
    Note: For min_reward, we only strictly enforce it if it's the final path,
    because reward accumulates over time. Cost, time, risk can be pruned early.
    """
    if path_cost > constraints.max_cost:
        return False
    if path_time > constraints.max_time:
        return False
    if path_risk > constraints.max_risk:
        return False
    
    # Only check minimum reward at the goal node, because it's monotonically increasing
    if is_final and path_reward < constraints.min_reward:
        return False
        
    return True

def run_dijkstra(G, start_node, goal_node, constraints):
    """
    Finds the minimum-cost feasible path using Dijkstra's algorithm.
    Respects hard constraints.
    """
    # Priority queue stores: (cost, current_node, path, time, risk, reward)
    # We prioritize by cost
    pq = []
    
    start_reward = G.nodes[start_node]['reward']
    start_risk = G.nodes[start_node]['risk']
    
    heapq.heappush(pq, (0.0, start_node, [start_node], 0.0, start_risk, start_reward))
    
    # To handle multiple constraints, we can't easily use a simple visited set 
    # because a higher-cost path might be the only one with low enough time/risk.
    # To prevent infinite loops in non-DAGs and limit explosion, we can track Pareto-optimal states
    # or just keep a loose visited dict tracking the minimum cost for a given node.
    # For a simple benchmark, we will use a loose visited set, but since we are generating DAGs, 
    # explosion is naturally bounded.
    best_costs = {}

    nodes_expanded = 0

    while pq:
        cost, u, path, time, risk, reward = heapq.heappop(pq)
        nodes_expanded += 1

        if u == goal_node:
            if is_feasible(cost, time, risk, reward, constraints, is_final=True):
                return path, cost, time, risk, reward, nodes_expanded

        # Optional pruning: if we have visited this node with strictly better stats, skip it
        # For simplicity in Dijkstra, we'll prune if we found a much cheaper path, but beware
        # that it might be suboptimal for time/risk. 
        if u in best_costs and best_costs[u] < cost * 0.5: # Loose pruning
            pass # We could continue here, but let's avoid strict visited lists for multi-constraint
            
        best_costs[u] = cost

        for v in G.successors(u):
            edge_data = G[u][v]
            new_cost = cost + edge_data['cost']
            new_time = time + edge_data['time']
            new_risk = risk + G.nodes[v]['risk']
            new_reward = reward + G.nodes[v]['reward']

            if is_feasible(new_cost, new_time, new_risk, new_reward, constraints, is_final=False):
                new_path = list(path)
                new_path.append(v)
                heapq.heappush(pq, (new_cost, v, new_path, new_time, new_risk, new_reward))

    return None, 0, 0, 0, 0, nodes_expanded
