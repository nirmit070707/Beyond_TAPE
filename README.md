# Adaptive Graph Planning Benchmark

This project is a standalone Python research project representing the **first experimental stage** of an adaptive graph planning system, inspired by the TAPE paper.

## 1. Research Question
How effective is a task-dependent state utility/reachability score for guiding graph-based planning under multiple constraints?

## 2. Problem Definition
We define a planning problem as finding a path in a graph from a start node to a goal node. The path must not violate any given hard constraints, and ideally, it should maximize a combined utility score representing the task's priorities.

## 3. Graph Representation
We use synthetically generated Directed Acyclic Graphs (DAGs) representing planning problems.
- **Node Attributes**: `reward`, `risk`, `confidence`
- **Edge Attributes**: `cost`, `time`
Every generated graph guarantees at least one feasible path.

## 4. Hard Constraints vs Utility Score
- **Hard Constraints**: A path that violates a hard constraint (e.g., maximum total cost, maximum total time) is immediately deemed infeasible and pruned. The constraints are non-negotiable.
- **Utility Score**: For feasible states, the utility score ranks the quality of the state. **The utility score ranks feasible states; it does not override hard constraints.**

## 5. State Utility / Reachability Formula
The utility of a state $s$ (a partial path) is computed using fixed weights:

$$
\text{Utility}(s) = 
  w_1 \cdot \text{norm\_reward} 
- w_2 \cdot \text{norm\_cost} 
- w_3 \cdot \text{norm\_time} 
- w_4 \cdot \text{norm\_risk} 
+ w_5 \cdot \text{norm\_confidence} 
- w_6 \cdot \text{norm\_goal\_dist}
$$

Normalization is done against approximate maximum values to ensure attributes with different scales do not disproportionately dominate the score. 

## 6. Algorithms Compared
- **Dijkstra**: Standard Dijkstra tailored to prune constraint-violating paths. Finds minimum-cost feasible path.
- **A\***: Uses a standard admissible heuristic (distance to goal) to guide search, while adhering to constraints.
- **Utility-Guided Search**: A Best-First Search guided entirely by the State Utility score.
- **ILP Baseline**: A formal optimization baseline modeled as a constrained shortest-path integer linear program using Google OR-Tools.

## 7. Benchmark Methodology
We generate graph instances of varying sizes (small=20, medium=50, large=100) across different constraint configurations (cost-constrained, time-constrained, risk-constrained, reward-constrained, multi-constrained). All algorithms are evaluated on the exact same graph instance and constraints for a fair comparison.

## 8. Metrics
For each algorithm, we measure:
- Success Rate
- Average Cost, Time, Risk, Reward
- Final Path Utility
- Nodes Expanded (proxy for search efficiency)
- Runtime (ms)

## 9. How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the benchmark:
   ```bash
   python main.py
   ```
Results, including CSVs and PNG charts, will be placed in the `results/` directory.

## 10. How to Add Another Algorithm
To add a new algorithm (e.g., dynamic weighting):
1. Create `planning/your_algorithm.py`.
2. Implement a function with the signature: `run_your_alg(G, start_node, goal_node, constraints)`.
3. Return `path, total_cost, total_time, total_risk, total_reward, nodes_expanded`.
4. Register the algorithm in `benchmark/runner.py` inside the `algorithms` dictionary.

---

### Conceptual Flow

```
Graph
  ↓
Constraint Filtering
  ↓
State Utility / Reachability Score
  ↓
Planning Algorithm
  ↓
Feasible Path
  ↓
Benchmark Metrics
```
