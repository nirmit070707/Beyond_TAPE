import pandas as pd
import os
from graph.graph_generator import generate_graph
from benchmark.runner import run_benchmark_on_graph
from visualization.plots import plot_benchmark_results, plot_graph_example

def run_experiment():
    print("Starting Adaptive Graph Planning Benchmark...")
    
    # Configuration
    graph_sizes = [20, 50, 100]  # small, medium, large
    instances_per_size = 5       # For quick execution, use 5. Change to 20 for full benchmark.
    constraint_categories = ['cost', 'time', 'risk', 'reward', 'multi']
    
    all_results = []
    
    # Store one graph for visualization
    sample_graph_data = None
    
    graph_id = 0
    for size in graph_sizes:
        print(f"Generating and running {instances_per_size} instances for size {size}...")
        for i in range(instances_per_size):
            # Same base seed for graph structure, different per instance
            base_seed = 42 + i
            
            for constraint_type in constraint_categories:
                # Generate graph with specific constraints
                G, start, goal, constraints = generate_graph(
                    num_nodes=size, 
                    density=0.1 if size > 50 else 0.2, 
                    seed=base_seed, 
                    constraint_type=constraint_type
                )
                
                # Run all algorithms
                results = run_benchmark_on_graph(graph_id, G, start, goal, constraints, constraint_type)
                
                for r in results:
                    all_results.append(r.to_dict())
                
                # Save first small graph for visualization
                if sample_graph_data is None and size == 20 and constraint_type == 'multi':
                    # Find a path to highlight (from Dijkstra)
                    sample_path = next((r.path for r in results if r.algorithm == 'Dijkstra' and r.success), None)
                    sample_graph_data = (G, start, goal, sample_path)
            
            graph_id += 1

    # Save to CSV
    df = pd.DataFrame(all_results)
    os.makedirs('results', exist_ok=True)
    df.to_csv('results/benchmark_full_results.csv', index=False)
    
    # Generate Summary CSV
    summary = df.groupby(['Constraint Type', 'Algorithm']).agg({
        'Success': 'mean',
        'Cost': 'mean',
        'Time': 'mean',
        'Risk': 'mean',
        'Reward': 'mean',
        'Utility': 'mean',
        'Nodes Expanded': 'mean',
        'Runtime (ms)': 'mean'
    }).reset_index()
    
    summary.rename(columns={'Success': 'Success Rate'}, inplace=True)
    summary.to_csv('results/benchmark_summary.csv', index=False)
    
    # Print Summary
    print("\n" + "="*60)
    print("BENCHMARK SUMMARY")
    print("="*60)
    print(summary.to_string(index=False))
    
    # Generate Plots
    print("\nGenerating plots in results/ ...")
    plot_benchmark_results(df, 'results')
    
    if sample_graph_data:
        G, start, goal, path = sample_graph_data
        plot_graph_example(G, start, goal, path, 'results/example_graph.png')
        
    print("Done! Results and visualizations are available in the 'results/' directory.")

if __name__ == "__main__":
    run_experiment()
