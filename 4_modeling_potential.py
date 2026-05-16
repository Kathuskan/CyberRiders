import pandas as pd
import os
import statsmodels.formula.api as smf

def train_and_predict():
    print("Starting Modeling Phase with External Features...")
    os.makedirs('output', exist_ok=True)
    
    # 1. Load Gold Features (Now includes POI data)
    data = pd.read_parquet('data/gold/model_features.parquet')
    
    # 2. Define the Model Formula
    # We now predict the ceiling based on transaction frequency AND nearby foot traffic drivers
    formula = 'Historical_Max_Volume ~ Transaction_Count + Nearby_Schools'
    
    print(f"Fitting Quantile Regression Model (tau=0.95)...")
    print(f"Formula: {formula}")
    
    # 3. Fit the model to the 95th percentile (Estimating the Latent Ceiling)
    mod = smf.quantreg(formula, data)
    res = mod.fit(q=0.95)
    
    # 4. Generate Predictions for January 2026
    data['Maximum_Monthly_Liters'] = res.predict(data)
    
    # 5. Sanity Check / Post-Processing
    # The uncapped potential cannot theoretically be lower than what an outlet has already sold historically.
    data['Maximum_Monthly_Liters'] = data[['Maximum_Monthly_Liters', 'Historical_Max_Volume']].max(axis=1)
    
    # 6. Format Final Output per Hackathon Requirements
    submission = data[['Outlet_ID', 'Maximum_Monthly_Liters']]
    submission.to_csv('output/CyberRiders_predictions.csv', index=False)
    
    print("\n✅ Predictions saved successfully to output/CyberRiders_predictions.csv")
    print("\n================ MODEL SUMMARY ================")
    print(res.summary())

if __name__ == "__main__":
    train_and_predict()