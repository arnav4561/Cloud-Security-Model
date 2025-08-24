# analysis.py (Final Version)
import pandas as pd
import matplotlib.pyplot as plt

def analyze_results():
    print("--- Analyzing Results ---")
    
    # --- Plot 1: Trust Score Evolution (from the full system results) ---
    try:
        # This now looks for the correctly named file
        df_full = pd.read_csv('results_full_system.csv') 
    except FileNotFoundError:
        print("Error: 'results_full_system.csv' not found. Please ensure you have run the test for the full system.")
        return

    plt.figure(figsize=(12, 7))
    for user in df_full['username'].unique():
        user_df = df_full[df_full['username'] == user].reset_index()
        plt.plot(user_df.index, user_df['trust_score'], marker='o', linestyle='-', label=f'User: {user}')
        
    plt.title('Trust Score Evolution Over Time')
    plt.xlabel('Number of Requests')
    plt.ylabel('Trust Score')
    plt.legend()
    plt.grid(True)
    plt.ylim(0, 1)
    plt.savefig('trust_evolution.png')
    print("✅ Saved trust evolution plot to 'trust_evolution.png'")
    plt.close()

    # --- Plot 2: Performance Overhead Comparison ---
    try:
        # This now looks for the correctly named file
        df_base = pd.read_csv('results_baseline.csv')
    except FileNotFoundError:
        print("Error: 'results_baseline.csv' not found. Please ensure you have run the test for the baseline system.")
        return
        
    # Calculate average latency for legitimate requests only
    avg_base = df_base[df_base['decision'] == 'GRANTED']['latency_ms'].mean()
    avg_full = df_full[df_full['decision'] == 'GRANTED']['latency_ms'].mean()
    
    if avg_base > 0:
        overhead_percent = ((avg_full - avg_base) / avg_base) * 100
    else:
        overhead_percent = 0

    print("\n--- Performance ---")
    print(f"Baseline System Average Latency: {avg_base:.2f} ms")
    print(f"Full System Average Latency:    {avg_full:.2f} ms")
    print(f"Performance Overhead:           {overhead_percent:.2f}%")

    # Create Bar Chart
    plt.figure(figsize=(8, 6))
    systems = ['Baseline (RBAC only)', 'Full System (with TMM)']
    latencies = [avg_base, avg_full]
    plt.bar(systems, latencies, color=['#4285F4', '#DB4437'])
    plt.ylabel('Average Latency (ms)')
    plt.title('Performance Overhead of Trust Management Module')
    plt.savefig('performance_overhead.png')
    print("✅ Saved performance overhead plot to 'performance_overhead.png'")
    plt.close()

if __name__ == "__main__":
    analyze_results()