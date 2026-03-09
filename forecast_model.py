import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
import os

def train_and_predict():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, 'facility.csv')
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        return {"error": "facility.csv not found"}
    
    X = df[['year']]
    y_patients = df['patients']
    y_beds = df['beds_used']
    y_wheelchairs = df['wheelchairs_used']
    
    # Model for patients
    model_patients = LinearRegression()
    model_patients.fit(X, y_patients)
    
    # Model for beds
    model_beds = LinearRegression()
    model_beds.fit(X, y_beds)
    
    # Model for wheelchairs
    model_wheelchairs = LinearRegression()
    model_wheelchairs.fit(X, y_wheelchairs)
    
    # Predict for 2026
    year_2026 = pd.DataFrame({'year': [2026]})
    pred_patients = int(model_patients.predict(year_2026)[0])
    pred_beds = int(model_beds.predict(year_2026)[0])
    pred_wheelchairs = int(model_wheelchairs.predict(year_2026)[0])
    
    return {
        "year": 2026,
        "expected_patients": pred_patients,
        "expected_beds": pred_beds,
        "expected_wheelchairs": pred_wheelchairs
    }

if __name__ == "__main__":
    print(train_and_predict())
