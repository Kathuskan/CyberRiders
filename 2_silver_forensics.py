import pandas as pd
import os

# Reusable Data Quality Functions [cite: 65]
def check_nulls(df, columns):
    """Flags rows with nulls in mandatory columns[cite: 71]."""
    mask = df[columns].isnull().any(axis=1)
    failed = df[mask].copy()
    clean = df[~mask].copy()
    if not failed.empty: failed['Failure_Reason'] = 'Null in mandatory field'
    return clean, failed

def check_positive_values(df, column):
    """Flags rows where values are <= 0 (e.g., impossible sales)[cite: 73]."""
    mask = df[column] <= 0
    failed = df[mask].copy()
    clean = df[~mask].copy()
    if not failed.empty: failed['Failure_Reason'] = f'Negative/Zero value in {column}'
    return clean, failed

def process_silver_layer():
    print("Starting Silver Data Forensics...")
    os.makedirs('data/silver/quarantine', exist_ok=True)
    
    # Load Bronze Parquet files
    try:
        transactions = pd.read_parquet('data/bronze/transactions_history_final.parquet')
    except FileNotFoundError:
        print("Bronze files not found. Run Script 1 first.")
        return

    # 1. Null Check [cite: 71]
    clean_tx, bad_nulls = check_nulls(transactions, ['Outlet_ID', 'Volume_Liters'])
    
    # 2. Value Range Check [cite: 73]
    clean_tx, bad_vols = check_positive_values(clean_tx, 'Volume_Liters')
    
    # Compile Quarantine [cite: 61]
    quarantined = pd.concat([bad_nulls, bad_vols])
    
    # Save Outputs
    clean_tx.to_parquet('data/silver/clean_transactions.parquet', index=False)
    if not quarantined.empty:
        quarantined.to_csv('data/silver/quarantine/rejected_transactions.csv', index=False)
    
    print(f"Silver processing complete. {len(quarantined)} records quarantined.")

if __name__ == "__main__":
    process_silver_layer()