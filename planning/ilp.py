from ortools.linear_solver import pywraplp
import networkx as nx

def run_ilp(G, start_node, goal_node, constraints):
    """
    Solves the constrained shortest path problem using Integer Linear Programming (ILP).
    This serves as a formal optimization baseline.
    Minimizes cost subject to flow conservation and time/risk/reward constraints.
    """
    solver = pywraplp.Solver.CreateSolver('SCIP')
    if not solver:
        return None, 0, 0, 0, 0, 0

    # Variables: x[u,v] = 1 if edge (u,v) is in the path, 0 otherwise
    x = {}
    for u, v in G.edges():
        x[u, v] = solver.IntVar(0, 1, f'x_{u}_{v}')

    # 1. Flow conservation constraints
    # For each node: sum of outgoing - sum of incoming = 
    #   1 if node == start
    #  -1 if node == goal
    #   0 otherwise
    for n in G.nodes():
        outgoing = [x[n, v] for v in G.successors(n)]
        incoming = [x[u, n] for u in G.predecessors(n)]
        
        flow = sum(outgoing) - sum(incoming)
        if n == start_node:
            solver.Add(flow == 1)
        elif n == goal_node:
            solver.Add(flow == -1)
        else:
            solver.Add(flow == 0)

    # Note: to calculate node-based risk and reward properly in ILP,
    # we can define a variable y[n] = 1 if node n is visited.
    # y[n] is 1 if sum of outgoing edges > 0 or if n == goal_node
    y = {}
    for n in G.nodes():
        y[n] = solver.IntVar(0, 1, f'y_{n}')
        if n == goal_node:
            solver.Add(y[n] == 1)
        else:
            # sum of outgoing = y[n]
            outgoing = [x[n, v] for v in G.successors(n)]
            solver.Add(sum(outgoing) == y[n])

    # 2. Hard Constraints
    
    # Cost
    if constraints.max_cost != float('inf'):
        total_cost = sum(x[u, v] * G[u][v]['cost'] for u, v in G.edges())
        solver.Add(total_cost <= constraints.max_cost)

    # Time
    if constraints.max_time != float('inf'):
        total_time = sum(x[u, v] * G[u][v]['time'] for u, v in G.edges())
        solver.Add(total_time <= constraints.max_time)

    # Risk
    if constraints.max_risk != float('inf'):
        total_risk = sum(y[n] * G.nodes[n]['risk'] for n in G.nodes())
        solver.Add(total_risk <= constraints.max_risk)

    # Reward
    if constraints.min_reward > 0:
        total_reward = sum(y[n] * G.nodes[n]['reward'] for n in G.nodes())
        solver.Add(total_reward >= constraints.min_reward)

    # Objective: Minimize cost
    objective_cost = sum(x[u, v] * G[u][v]['cost'] for u, v in G.edges())
    solver.Minimize(objective_cost)

    # Solve
    status = solver.Solve()

    if status == pywraplp.Solver.OPTIMAL:
        # Reconstruct path
        path = [start_node]
        current = start_node
        
        actual_cost = 0.0
        actual_time = 0.0
        
        while current != goal_node:
            for v in G.successors(current):
                if x[current, v].solution_value() > 0.5:
                    path.append(v)
                    actual_cost += G[current][v]['cost']
                    actual_time += G[current][v]['time']
                    current = v
                    break
        
        actual_risk = sum(G.nodes[n]['risk'] for n in path)
        actual_reward = sum(G.nodes[n]['reward'] for n in path)
        
        # ILP nodes expanded is not directly comparable, use 0
        return path, actual_cost, actual_time, actual_risk, actual_reward, 0
    else:
        return None, 0, 0, 0, 0, 0
