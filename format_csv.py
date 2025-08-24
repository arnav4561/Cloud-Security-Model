# format_csv.py

import pandas as pd
from tabulate import tabulate

def print_results_as_table(filename):
    """Reads a CSV file and prints its contents as a formatted table."""
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(filename)
        
        # Use the tabulate library to format the DataFrame
        # The 'headers="keys"' part tells it to use the column names as headers
        # The 'tablefmt="grid"' part gives it a nice boxy style
        table = tabulate(df, headers='keys', tablefmt='grid', showindex=False)
        
        print(f"\n--- Results from: {filename} ---")
        print(table)
        
    except FileNotFoundError:
        print(f"\n--- SKIPPING: {filename} (File not found) ---")
    except Exception as e:
        print(f"\nAn error occurred while processing {filename}: {e}")

if __name__ == "__main__":
    print_results_as_table('results_baseline.csv')
    print_results_as_table('results_full_system.csv')