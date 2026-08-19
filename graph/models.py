from dataclasses import dataclass

@dataclass
class TaskConstraints:
    """
    Defines the hard constraints for a planning problem.
    A path that violates any of these constraints is considered infeasible.
    """
    max_cost: float = float('inf')
    max_time: float = float('inf')
    max_risk: float = 1.0  # Typically risk is in [0, 1] or can be additive
    min_reward: float = 0.0
