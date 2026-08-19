import random
import networkx as nx
import numpy as np
from config import NODE_ATTR_BOUNDS, EDGE_ATTR_BOUNDS
from .models import TaskConstraints

def generate_graph(num_nodes=50, density=0.1, seed=42, constraint_type='multi'):
    """
    Generates a directed acyclic graph (DAG) representing a planning problem.
    Ensures that node 0 is the start node and node num_nodes-1 is the goal.
    Returns: (G, start_node, goal_node, TaskConstraints)
    """
    random.seed(seed)
    np.random.seed(seed)
    
    # Generate a random DAG
    G = nx.DiGraph()
    G.add_nodes_from(range(num_nodes))
    
    start_node = 0
    goal_node = num_nodes - 1
    
    # Add random edges (DAG property: i -> j only if i < j)
    for i in range(num_nodes):
        for j in range(i + 1, num_nodes):
            if random.random() < density:
                # Edge attributes
                c = random.uniform(*EDGE_ATTR_BOUNDS['cost'])
                t = random.uniform(*EDGE_ATTR_BOUNDS['time'])
                G.add_edge(i, j, cost=c, time=t)

    # Ensure at least one path from start to goal
    if not nx.has_path(G, start_node, goal_node):
        current = start_node
        while current < goal_node:
            next_node = random.randint(current + 1, goal_node)
            if not G.has_edge(current, next_node):
                c = random.uniform(*EDGE_ATTR_BOUNDS['cost'])
                t = random.uniform(*EDGE_ATTR_BOUNDS['time'])
                G.add_edge(current, next_node, cost=c, time=t)
            current = next_node

    # Node attributes
    for n in G.nodes():
        G.nodes[n]['reward'] = random.uniform(*NODE_ATTR_BOUNDS['reward'])
        G.nodes[n]['risk'] = random.uniform(*NODE_ATTR_BOUNDS['risk'])
        G.nodes[n]['confidence'] = random.uniform(*NODE_ATTR_BOUNDS['confidence'])

    # Find a feasible baseline path (e.g., shortest path by hops) to set constraints
    try:
        baseline_path = nx.shortest_path(G, start_node, goal_node)
    except nx.NetworkXNoPath:
        # Fallback (should not happen due to the path guarantee above)
        baseline_path = [start_node, goal_node]
        G.add_edge(start_node, goal_node, cost=10.0, time=10.0)

    # Calculate baseline metrics
    path_cost = sum(G[u][v]['cost'] for u, v in zip(baseline_path[:-1], baseline_path[1:]))
    path_time = sum(G[u][v]['time'] for u, v in zip(baseline_path[:-1], baseline_path[1:]))
    # Risk is additive or multiplicative? Let's use additive for simplicity (or max risk).
    # The requirement says "maximum total risk", so let's make it additive.
    path_risk = sum(G.nodes[n]['risk'] for n in baseline_path)
    path_reward = sum(G.nodes[n]['reward'] for n in baseline_path)

    # Define constraints based on constraint_type
    # We relax the constraints relative to the baseline to ensure feasibility
    constraints = TaskConstraints()
    
    if constraint_type == 'cost':
        constraints.max_cost = path_cost * 1.5
    elif constraint_type == 'time':
        constraints.max_time = path_time * 1.5
    elif constraint_type == 'risk':
        constraints.max_risk = path_risk * 1.5
    elif constraint_type == 'reward':
        constraints.min_reward = path_reward * 0.5
    elif constraint_type == 'multi':
        constraints.max_cost = path_cost * 1.5
        constraints.max_time = path_time * 1.5
        constraints.max_risk = path_risk * 1.5
        constraints.min_reward = path_reward * 0.5
    
    return G, start_node, goal_node, constraints

