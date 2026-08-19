from dataclasses import dataclass
from typing import Optional, List

@dataclass
class BenchmarkResult:
    graph_id: int
    graph_size: int
    constraint_type: str
    algorithm: str
    
    success: bool
    path: Optional[List[int]]
    
    total_cost: float
    total_time: float
    total_risk: float
    total_reward: float
    final_utility: float
    
    path_length: int
    nodes_expanded: int
    planning_time_ms: float

    def to_dict(self):
        return {
            'Graph ID': self.graph_id,
            'Graph Size': self.graph_size,
            'Constraint Type': self.constraint_type,
            'Algorithm': self.algorithm,
            'Success': self.success,
            'Cost': self.total_cost,
            'Time': self.total_time,
            'Risk': self.total_risk,
            'Reward': self.total_reward,
            'Utility': self.final_utility,
            'Path Length': self.path_length,
            'Nodes Expanded': self.nodes_expanded,
            'Runtime (ms)': self.planning_time_ms
        }
