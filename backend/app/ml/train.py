import os
import logging
import datetime
import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

logger = logging.getLogger("airguardian.ml.train")

DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "datasets", "historical_aqi.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "aqi_xgboost.json")

def generate_synthetic_delhi_aqi_data(num_days: int = 1095) -> pd.DataFrame:
    """
    Generates realistic synthetic daily historical AQI data for Delhi (3 years)
    modeling seasonal trends (winter peaks, monsoon dips, weather effects).
    """
    logger.info(f"Generating {num_days} days of synthetic Delhi AQI data...")
    np.random.seed(42)
    start_date = datetime.date(2023, 1, 1)
    
    dates = [start_date + datetime.timedelta(days=i) for i in range(num_days)]
    
    data = []
    for d in dates:
        month = d.month
        day_of_year = d.timetuple().tm_yday
        
        # Weather simulation
        # Temperature (peaks in May/June ~ 40C, dips in Jan ~ 8C)
        temp = 25 - 15 * np.cos(2 * np.pi * (day_of_year - 15) / 365) + np.random.normal(0, 2)
        
        # Humidity (peaks in Aug ~ 80%, dips in May ~ 25%)
        humidity = 55 + 25 * np.sin(2 * np.pi * (day_of_year - 180) / 365) + np.random.normal(0, 5)
        humidity = max(10.0, min(100.0, humidity))
        
        # Wind speed (higher in summer, low in winter ~ temperature inversion)
        wind_speed = 3.5 - 1.5 * np.cos(2 * np.pi * (day_of_year - 180) / 365) + np.random.normal(0, 0.5)
        wind_speed = max(0.5, wind_speed)
        
        # AQI Simulation:
        # Base AQI has a strong seasonal wave peaking in November (day 310) and low in July (day 200)
        # November peak: stubble burning + winter inversion -> AQI 350-480
        # July dip: monsoon wash out -> AQI 40-90
        seasonal_factor = 260 + 180 * np.cos(2 * np.pi * (day_of_year - 315) / 365)
        
        # Add weather effects (high wind disperses pollutants -> lower AQI, high humidity/low temp -> higher AQI)
        weather_effect = -25 * (wind_speed - 2.5) + 1.5 * (humidity - 50) - 2.0 * (temp - 25)
        
        # Random noise
        noise = np.random.normal(0, 25)
        
        aqi = seasonal_factor + weather_effect + noise
        aqi = max(15.0, min(500.0, aqi)) # AQI capped at 500
        
        # PM2.5 standard estimation (linear representation of AQI)
        pm25 = aqi * 0.75 + np.random.normal(0, 5)
        pm25 = max(5.0, pm25)
        
        data.append({
            "timestamp": d.strftime("%Y-%m-%d"),
            "aqi": round(aqi, 1),
            "pm25": round(pm25, 1),
            "temp": round(temp, 1),
            "humidity": round(humidity, 1),
            "wind_speed": round(wind_speed, 1)
        })
        
    df = pd.DataFrame(data)
    os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
    df.to_csv(DATASET_PATH, index=False)
    logger.info(f"Saved synthetic dataset to: {DATASET_PATH}")
    return df

def train_aqi_model():
    """Trains an XGBoost model on the historical dataset."""
    if not os.path.exists(DATASET_PATH):
        df = generate_synthetic_delhi_aqi_data()
    else:
        df = pd.read_csv(DATASET_PATH)
        
    # Feature Engineering
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['day_of_year'] = df['timestamp'].dt.dayofyear
    df['month'] = df['timestamp'].dt.month
    
    # Lag Features (Use past 3 days of AQI to predict future)
    df['aqi_lag_1'] = df['aqi'].shift(1)
    df['aqi_lag_2'] = df['aqi'].shift(2)
    df['aqi_lag_3'] = df['aqi'].shift(3)
    
    # Drop rows with NaN due to shift
    df = df.dropna().copy()
    
    features = ['temp', 'humidity', 'wind_speed', 'day_of_year', 'month', 'aqi_lag_1', 'aqi_lag_2', 'aqi_lag_3']
    target = 'aqi'
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    logger.info("Training XGBoost Regressor...")
    model = XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=5, random_state=42)
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    
    logger.info(f"Model Evaluation: MAE={mae:.2f}, RMSE={rmse:.2f}")
    
    # Save the model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    model.save_model(MODEL_PATH)
    logger.info(f"Model saved to: {MODEL_PATH}")
    
    # Retain the feature list for prediction mapping
    return model

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    train_aqi_model()
