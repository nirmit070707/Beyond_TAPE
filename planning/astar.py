import heapq
from .dijkstra import is_feasible

def run_astar(G, start_node, goal_node, constraints):
    """
    Finds a feasible path using A* search.
    The primary heuristic here is the estimated cost to the goal,
    which we approximate using node IDs (distance).
    """
    pq = []
    
    start_reward = G.nodes[start_node]['reward']
    start_risk = G.nodes[start_node]['risk']
    
    # We need a simple heuristic for A* cost to goal.
    # In this synthetic DAG, let's assume the min edge cost is 1.0.
    # Heuristic = (goal_node - current_node) * min_edge_cost
    min_edge_cost = 1.0 
    
    def heuristic(u):
        return abs(goal_node - u) * min_edge_cost

    h_start = heuristic(start_node)
    
    # (f_score, cost, current_node, path, time, risk, reward)
    heapq.heappush(pq, (h_start, 0.0, start_node, [start_node], 0.0, start_risk, start_reward))
    
    nodes_expanded = 0

    while pq:
        f_score, cost, u, path, time, risk, reward = heapq.heappop(pq)
        nodes_expanded += 1

        if u == goal_node:
            if is_feasible(cost, time, risk, reward, constraints, is_final=True):
                return path, cost, time, risk, reward, nodes_expanded

        for v in G.successors(u):
            edge_data = G[u][v]
            new_cost = cost + edge_data['cost']
            new_time = time + edge_data['time']
            new_risk = risk + G.nodes[v]['risk']
            new_reward = reward + G.nodes[v]['reward']

            if is_feasible(new_cost, new_time, new_risk, new_reward, constraints, is_final=False):
                new_path = list(path)
                new_path.append(v)
                
                f_next = new_cost + heuristic(v)
                heapq.heappush(pq, (f_next, new_cost, v, new_path, new_time, new_risk, new_reward))

    return None, 0, 0, 0, 0, nodes_expanded
