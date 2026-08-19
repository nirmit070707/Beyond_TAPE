import matplotlib.pyplot as plt
import networkx as nx
import seaborn as sns
import pandas as pd
import os

def plot_graph_example(G, start_node, goal_node, path=None, save_path=None):
    """
    Draws a simple visualization of the graph and the selected path.
    """
    plt.figure(figsize=(10, 8))
    
    # Use topological sort for a DAG layout if possible
    try:
        pos = nx.nx_agraph.graphviz_layout(G, prog='dot')
    except:
        pos = nx.spring_layout(G, seed=42)
        
    # Draw all nodes and edges
    nx.draw_networkx_nodes(G, pos, node_color='lightgray', node_size=500)
    nx.draw_networkx_edges(G, pos, edge_color='gray', arrows=True, alpha=0.5)
    
    # Highlight start and goal
    nx.draw_networkx_nodes(G, pos, nodelist=[start_node], node_color='green', node_size=700)
    nx.draw_networkx_nodes(G, pos, nodelist=[goal_node], node_color='red', node_size=700)
    
    # Highlight path
    if path:
        path_edges = list(zip(path[:-1], path[1:]))
        nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='lightblue', node_size=500)
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='blue', width=2, arrows=True)
        
    nx.draw_networkx_labels(G, pos)
    
    plt.title("Example Graph Visualization")
    plt.axis('off')
    
    if save_path:
        plt.savefig(save_path, bbox_inches='tight')
    plt.close()


def plot_benchmark_results(results_df, save_dir):
    """
    Generates bar charts comparing algorithm performance across constraints.
    """
    os.makedirs(save_dir, exist_ok=True)
    sns.set_theme(style="whitegrid")
    
    metrics = {
        'Success Rate (%)': 'Success',
        'Average Cost': 'Cost',
        'Average Utility': 'Utility',
        'Nodes Expanded': 'Nodes Expanded',
        'Runtime (ms)': 'Runtime (ms)'
    }
    
    for title, col in metrics.items():
        plt.figure(figsize=(10, 6))
        
        if col == 'Success':
            # Calculate success percentage
            summary = results_df.groupby(['Constraint Type', 'Algorithm'])[col].mean().reset_index()
            summary[col] *= 100
            y_col = col
            ylabel = title
        else:
            # Average for successful runs only
            successful_runs = results_df[results_df['Success'] == True]
            if successful_runs.empty:
                continue
            summary = successful_runs.groupby(['Constraint Type', 'Algorithm'])[col].mean().reset_index()
            y_col = col
            ylabel = title

        sns.barplot(data=summary, x='Constraint Type', y=y_col, hue='Algorithm')
        plt.title(f"{title} by Constraint Type and Algorithm")
        plt.ylabel(ylabel)
        plt.legend(title='Algorithm', bbox_to_anchor=(1.05, 1), loc='upper left')
        
        filename = title.replace(' ', '_').replace('(%)', '').replace('(', '').replace(')', '').strip().lower() + '.png'
        plt.savefig(os.path.join(save_dir, filename), bbox_inches='tight')
        plt.close()
