import networkx as nx
from config import UTILITY_WEIGHTS

class StateScorer:
    def __init__(self, G, goal_node):
        self.G = G
        self.goal_node = goal_node
        self.weights = UTILITY_WEIGHTS
        
        # Precompute bounds for normalization based on the graph
        self.max_node_reward = max(nx.get_node_attributes(G, 'reward').values()) if G.nodes else 1.0
        self.max_node_risk = max(nx.get_node_attributes(G, 'risk').values()) if G.nodes else 1.0
        
        edges = list(G.edges(data=True))
        self.max_edge_cost = max([d['cost'] for u, v, d in edges]) if edges else 1.0
        self.max_edge_time = max([d['time'] for u, v, d in edges]) if edges else 1.0
        
        # Rough upper bounds for a path (assuming max length = number of nodes)
        self.N = len(G.nodes)
        self.max_path_reward = self.max_node_reward * self.N
        self.max_path_risk = self.max_node_risk * self.N
        self.max_path_cost = self.max_edge_cost * self.N
        self.max_path_time = self.max_edge_time * self.N
        
        # Goal distance normalization (max distance is N)
        self.max_goal_distance = self.N

    def compute_utility(self, current_node, path_cost, path_time, path_reward, path_risk, current_confidence, steps_to_goal=None):
        """
        Calculates the State Utility / Reachability Score for a given partial path state.
        
        Utility(s) =
            w1 * normalized_reward
          - w2 * normalized_cost
          - w3 * normalized_time
          - w4 * normalized_risk
          + w5 * normalized_confidence
          - w6 * normalized_goal_distance
        """
        if steps_to_goal is None:
            # Simple heuristic: difference in node IDs if DAG, or just 1 if not known
            steps_to_goal = abs(self.goal_node - current_node)

        # Normalize attributes
        norm_reward = path_reward / self.max_path_reward if self.max_path_reward > 0 else 0
        norm_cost = path_cost / self.max_path_cost if self.max_path_cost > 0 else 0
        norm_time = path_time / self.max_path_time if self.max_path_time > 0 else 0
        norm_risk = path_risk / self.max_path_risk if self.max_path_risk > 0 else 0
        norm_confidence = current_confidence  # Assuming already in [0, 1]
        norm_goal_dist = steps_to_goal / self.max_goal_distance if self.max_goal_distance > 0 else 0

        # Calculate score
        utility = (
            self.weights['w_reward'] * norm_reward
            - self.weights['w_cost'] * norm_cost
            - self.weights['w_time'] * norm_time
            - self.weights['w_risk'] * norm_risk
            + self.weights['w_confidence'] * norm_confidence
            - self.weights['w_goal_distance'] * norm_goal_dist
        )
        return utility
