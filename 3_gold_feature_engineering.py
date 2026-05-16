import pandas as pd
import os

def process_gold_layer():
    print("Starting Gold Feature Engineering...")
    os.makedirs('data/gold', exist_ok=True)
    
    # 1. Load Clean Silver Data
    tx = pd.read_parquet('data/silver/clean_transactions.parquet')
    
    # 2. Feature Engineering: Historical Maximums
    features = tx.groupby('Outlet_ID').agg(
        Historical_Max_Volume=('Volume_Liters', 'max'),
        Transaction_Count=('Volume_Liters', 'count')
    ).reset_index()
    
    # 3. Load Scraped POI Data
    try:
        poi_data = pd.read_csv('data/silver/scraped_poi_data.csv')
        
        # 4. Merge POI data into the main feature set
        print("Merging external POI data...")
        features = pd.merge(features, poi_data, on='Outlet_ID', how='left')
        
        # Fill missing POI data with 0 for outlets we haven't scraped yet
        features['Nearby_Schools'] = features['Nearby_Schools'].fillna(0)
        
    except FileNotFoundError:
        print("Warning: scraped_poi_data.csv not found. Proceeding without external data.")
    
    # 5. Save Model-Ready Gold Features
    features.to_parquet('data/gold/model_features.parquet', index=False)
    print("Gold features generated and saved to data/gold/model_features.parquet.")

if __name__ == "__main__":
    process_gold_layer()