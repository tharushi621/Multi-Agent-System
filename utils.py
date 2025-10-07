# utils.py
import pandas as pd
import matplotlib.pyplot as plt
import os

def summarize_model(model):
    os.makedirs("outputs", exist_ok=True)

    # Convert list of dicts to DataFrame
    df = pd.DataFrame(model.datacollector)

    # Save CSV
    csv_path = "outputs/simulation_log.csv"
    df.to_csv(csv_path, index=False)
    print(f"Simulation log saved to {csv_path}")

    # Plot TotalPurchases over steps
    plt.figure(figsize=(8,5))
    plt.plot(df["Step"], df["TotalPurchases"], marker='o', linestyle='-', color='b')
    plt.title("Total Purchases Over Time")
    plt.xlabel("Step")
    plt.ylabel("Total Purchases")
    plt.grid(True)
    plt.tight_layout()
    graph_path = "outputs/total_purchases_plot.png"
    plt.savefig(graph_path)
    plt.close()
    print(f"Graph saved to {graph_path}")

    return df
