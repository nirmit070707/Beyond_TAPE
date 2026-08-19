import time
from .metrics import BenchmarkResult
from planning.dijkstra import run_dijkstra
from planning.astar import run_astar
from planning.utility_search import run_utility_search
from planning.ilp import run_ilp
from scoring.state_utility import StateScorer

def run_benchmark_on_graph(graph_id, G, start_node, goal_node, constraints, constraint_type):
    """
    Runs all algorithms on the given graph and returns a list of BenchmarkResults.
    """
    results = []
    
    algorithms = {
        'Dijkstra': run_dijkstra,
        'A*': run_astar,
        'Utility-Guided': run_utility_search,
        'ILP Baseline': run_ilp
    }
    
    graph_size = len(G.nodes)
    scorer = StateScorer(G, goal_node)
    
    for alg_name, alg_func in algorithms.items():
        start_time = time.perf_counter()
        
        path, cost, time_val, risk, reward, nodes_exp = alg_func(G, start_node, goal_node, constraints)
        
        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000
        
        success = path is not None
        
        if success:
            final_conf = G.nodes[goal_node]['confidence']
            final_utility = scorer.compute_utility(goal_node, cost, time_val, reward, risk, final_conf, steps_to_goal=0)
            path_len = len(path)
        else:
            final_utility = 0.0
            path_len = 0
            
        res = BenchmarkResult(
            graph_id=graph_id,
            graph_size=graph_size,
            constraint_type=constraint_type,
            algorithm=alg_name,
            success=success,
            path=path,
            total_cost=cost if success else 0.0,
            total_time=time_val if success else 0.0,
            total_risk=risk if success else 0.0,
            total_reward=reward if success else 0.0,
            final_utility=final_utility,
            path_length=path_len,
            nodes_expanded=nodes_exp,
            planning_time_ms=elapsed_ms
        )
        
        results.append(res)
        
    return results
