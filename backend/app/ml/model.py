import os
import logging
import datetime
import numpy as np
import pandas as pd
from xgboost import XGBRegressor
from app.ml.train import MODEL_PATH, train_aqi_model, DATASET_PATH

logger = logging.getLogger("airguardian.ml.model")

class AQIPredictor:
    """Predicts future AQI using the trained XGBoost model."""
    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        try:
            if not os.path.exists(MODEL_PATH):
                logger.info("XGBoost model not found. Training a new model...")
                train_aqi_model()
            
            self.model = XGBRegressor()
            self.model.load_model(MODEL_PATH)
            logger.info("XGBoost AQI Model loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading XGBoost model: {e}")
            self.model = None

    def predict_forecast(self, current_aqi: float, temp: float, humidity: float, wind_speed: float) -> dict:
        """
        Predicts AQI for the next 6, 12, and 24 hours.
        Integrates current weather parameters and diurnal variations.
        """
        now = datetime.datetime.now()
        day_of_year = now.timetuple().tm_yday
        month = now.month
        
        forecast = {}
        
        # Diurnal (hourly) factors in Delhi:
        # AQI is typically higher (worse) in early mornings (6 AM - 9 AM) due to inversion.
        # It improves in the afternoon (1 PM - 4 PM) due to solar heating raising the boundary layer.
        # It degrades again in late evening.
        def get_diurnal_factor(hour: int) -> float:
            # Shifted sine wave peaking at 8 AM, low at 3 PM
            rad = 2 * np.pi * (hour - 8) / 24
            return 0.15 * np.cos(rad) # +/- 15% variation

        hours_to_predict = [6, 12, 24]
        
        for h in hours_to_predict:
            future_time = now + datetime.timedelta(hours=h)
            future_hour = future_time.hour
            
            # Predict daily base AQI using model features
            # We approximate lag AQI using current AQI
            if self.model:
                try:
                    # Prepare features: ['temp', 'humidity', 'wind_speed', 'day_of_year', 'month', 'aqi_lag_1', 'aqi_lag_2', 'aqi_lag_3']
                    features_df = pd.DataFrame([{
                        'temp': temp,
                        'humidity': humidity,
                        'wind_speed': wind_speed,
                        'day_of_year': day_of_year,
                        'month': month,
                        'aqi_lag_1': current_aqi,
                        'aqi_lag_2': current_aqi,
                        'aqi_lag_3': current_aqi
                    }])
                    base_predicted = float(self.model.predict(features_df)[0])
                except Exception as e:
                    logger.error(f"Model prediction failed: {e}. Using fallback.")
                    base_predicted = current_aqi
            else:
                base_predicted = current_aqi

            # Apply diurnal correction
            diurnal_corr = get_diurnal_factor(future_hour)
            predicted_aqi = base_predicted * (1.0 + diurnal_corr)
            
            # Dampen forecasting over time if we don't have intermediate steps
            # (regression to mean/current)
            if h == 6:
                predicted_aqi = 0.7 * current_aqi + 0.3 * predicted_aqi
            elif h == 12:
                predicted_aqi = 0.4 * current_aqi + 0.6 * predicted_aqi
                
            predicted_aqi = max(15.0, min(500.0, predicted_aqi))
            
            forecast[f"{h}h"] = round(predicted_aqi, 1)
            
        return forecast

_predictor = None

def get_aqi_predictor() -> AQIPredictor:
    global _predictor
    if _predictor is None:
        _predictor = AQIPredictor()
    return _predictor
