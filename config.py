# config.py

# ==========================================
# 1. State Utility Function Weights
# ==========================================
# Utility(s) =
#     w1 * normalized_reward
#   - w2 * normalized_cost
#   - w3 * normalized_time
#   - w4 * normalized_risk
#   + w5 * normalized_confidence
#   - w6 * normalized_goal_distance

UTILITY_WEIGHTS = {
    'w_reward': 1.0,
    'w_cost': 1.0,
    'w_time': 1.0,
    'w_risk': 1.0,
    'w_confidence': 1.0,
    'w_goal_distance': 1.0
}

# ==========================================
# 2. Graph Generation Bounds
# ==========================================
NODE_ATTR_BOUNDS = {
    'reward': (0.0, 100.0),
    'risk': (0.0, 1.0),
    'confidence': (0.0, 1.0)
}

EDGE_ATTR_BOUNDS = {
    'cost': (1.0, 50.0),
    'time': (1.0, 20.0)
}

# Default node count for testing
DEFAULT_NUM_NODES = 50
DEFAULT_DENSITY = 0.1
DEFAULT_SEED = 42
