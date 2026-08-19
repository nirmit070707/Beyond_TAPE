import heapq
from .dijkstra import is_feasible
from scoring.state_utility import StateScorer

def run_utility_search(G, start_node, goal_node, constraints):
    """
    Finds a feasible path using a Best-First Search guided by the State Utility / Reachability Score.
    Respects hard constraints.
    """
    scorer = StateScorer(G, goal_node)
    
    pq = []
    
    start_reward = G.nodes[start_node]['reward']
    start_risk = G.nodes[start_node]['risk']
    start_confidence = G.nodes[start_node]['confidence']
    
    u_start = scorer.compute_utility(
        start_node, 0.0, 0.0, start_reward, start_risk, start_confidence
    )
    
    # Priority Queue uses negative utility because Python's heapq is a min-heap
    # ( -utility, cost, current_node, path, time, risk, reward, confidence )
    heapq.heappush(pq, (-u_start, 0.0, start_node, [start_node], 0.0, start_risk, start_reward, start_confidence))
    
    nodes_expanded = 0

    while pq:
        neg_u, cost, u, path, time, risk, reward, conf = heapq.heappop(pq)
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
            # Simple aggregation of confidence, could also be min/multiplicative. 
            # We'll just take the node's confidence for the state utility.
            new_conf = G.nodes[v]['confidence']

            if is_feasible(new_cost, new_time, new_risk, new_reward, constraints, is_final=False):
                new_path = list(path)
                new_path.append(v)
                
                new_u = scorer.compute_utility(v, new_cost, new_time, new_reward, new_risk, new_conf)
                
                heapq.heappush(pq, (-new_u, new_cost, v, new_path, new_time, new_risk, new_reward, new_conf))

    return None, 0, 0, 0, 0, nodes_expanded
