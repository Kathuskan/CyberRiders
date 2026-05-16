import pandas as pd
import os

def ingest_to_bronze():
    print("Starting Bronze Ingestion...")
    os.makedirs('data/bronze', exist_ok=True)
    
    # Define your raw files (assuming they are placed here manually)
    raw_files = {
        'transactions': 'data/bronze/transactions_history_final.csv',
        'outlets': 'data/bronze/outlet_master.csv'
    }
    
    for name, filepath in raw_files.items():
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            # Save as parquet for performance
            parquet_path = filepath.replace('.csv', '.parquet')
            df.to_parquet(parquet_path, index=False)
            print(f"Successfully ingested {name} to {parquet_path}")
        else:
            print(f"File not found: {filepath}")

if __name__ == "__main__":
    ingest_to_bronze()