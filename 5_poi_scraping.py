import pandas as pd
import requests
import time
import os

def get_poi_counts(lat, lon, radius=3000):
    """
    Queries the Overpass API for POIs within a given radius (in meters) of a lat/lon.
    """
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    # Overpass QL query: Look for schools and bus stations around the coordinate
    overpass_query = f"""
    [out:json];
    (
      node["amenity"="school"](around:{radius},{lat},{lon});
      node["highway"="bus_stop"](around:{radius},{lat},{lon});
    );
    out count;
    """
    
    try:
        response = requests.post(overpass_url, data={'data': overpass_query})
        response.raise_for_status()
        data = response.json()
        
        # Extract counts (Overpass returns a 'tags' dict inside 'elements' for count queries)
        if 'elements' in data and len(data['elements']) > 0:
            counts = data['elements'][0].get('tags', {})
            schools = int(counts.get('nodes', 0)) # simplified extraction
            # For a more robust script, you'd parse exact amenities, but this gets us started.
            return schools
        return 0
        
    except Exception as e:
        print(f"Error querying {lat}, {lon}: {e}")
        return 0

def process_poi_data():
    print("Starting POI Scraping...")
    
    # 1. Load your clean outlet master data (assuming it has Latitude and Longitude)
    # Using a placeholder path; adjust to match your Silver layer outlets
    try:
        outlets = pd.read_parquet('data/bronze/outlet_master.parquet') 
    except FileNotFoundError:
        print("Outlet data not found. Check your file path.")
        return

    # To avoid rate-limiting from Overpass, let's just test the first 5 outlets
    print("Testing Overpass API on the first 5 outlets...")
    test_outlets = outlets.head(5).copy()
    
    poi_results = []
    for index, row in test_outlets.iterrows():
        lat = row.get('Latitude') 
        lon = row.get('Longitude')
        
        if pd.notnull(lat) and pd.notnull(lon):
            print(f"Fetching POIs for Outlet {row['Outlet_ID']}...")
            school_count = get_poi_counts(lat, lon)
            poi_results.append({'Outlet_ID': row['Outlet_ID'], 'Nearby_Schools': school_count})
            
            # Crucial: Sleep to respect Overpass API rate limits
            time.sleep(1.5) 
        else:
            poi_results.append({'Outlet_ID': row['Outlet_ID'], 'Nearby_Schools': 0})

    poi_df = pd.DataFrame(poi_results)
    
    os.makedirs('data/silver', exist_ok=True)
    poi_df.to_csv('data/silver/scraped_poi_data.csv', index=False)
    print("Test POI data saved to data/silver/scraped_poi_data.csv")

if __name__ == "__main__":
    process_poi_data()