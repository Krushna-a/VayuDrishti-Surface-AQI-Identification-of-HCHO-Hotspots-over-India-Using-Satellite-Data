"""
predict.py
==========
High-Performance Model Serving & Inference Pipeline for India-Wide AQI Prediction.

Provides:
- `AQIPredictor`: Production inference engine for station-hourly multi-horizon
  pollutant forecasting (PM2.5 next-hour, PM10 next-hour, PM2.5 6-hour ahead)
  and official CPCB AQI sub-index/category mapping.
- Automatic feature alignment, robust missing-feature imputation using training medians,
  physical non-negativity constraint enforcement, and health alert grading.
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import joblib
import numpy as np
import pandas as pd

# Suppress loky CPU core count warning on Windows sandbox
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

from src.features.aqi_calculator import (
    calculate_sub_index,
    get_aqi_category,
    BREAKPOINTS
)

DEFAULT_MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models"


class AQIPredictor:
    """
    Inference engine for real-time station-hourly air quality prediction.
    
    Loads pre-trained gradient-boosted models, imputer transformers,
    and feature configurations to provide multi-horizon forecasts.
    """

    def __init__(self, models_dir: Union[str, Path] = DEFAULT_MODELS_DIR):
        self.models_dir = Path(models_dir)
        if not self.models_dir.exists():
            raise FileNotFoundError(f"Models directory not found: {self.models_dir}")

        # Load feature schema
        feat_path = self.models_dir / "feature_names.json"
        if not feat_path.exists():
            raise FileNotFoundError(f"Feature schema not found: {feat_path}")
        with open(feat_path, "r", encoding="utf-8") as f:
            self.feature_names: List[str] = json.load(f)

        # Load imputer & default fallback statistics
        imputer_path = self.models_dir / "imputer.joblib"
        if imputer_path.exists():
            self.imputer = joblib.load(imputer_path)
            self.feature_defaults = dict(zip(self.feature_names, self.imputer.statistics_))
        else:
            self.imputer = None
            self.feature_defaults = {col: 0.0 for col in self.feature_names}

        # Load models
        self.model_pm25_1h = joblib.load(self.models_dir / "champion_pm25_hgb.joblib")
        self.model_pm10_1h = joblib.load(self.models_dir / "pm10_hgb.joblib")
        self.model_pm25_6h = joblib.load(self.models_dir / "pm25_lead6h_hgb.joblib")

        # Load dedicated 24-hour forecasting models if available
        pm25_24h_path = self.models_dir / "pm25_lead24h_hgb.joblib"
        self.model_pm25_24h = joblib.load(pm25_24h_path) if pm25_24h_path.exists() else None

        pm10_24h_path = self.models_dir / "pm10_lead24h_hgb.joblib"
        self.model_pm10_24h = joblib.load(pm10_24h_path) if pm10_24h_path.exists() else None

        # Load 24h evaluation metadata if present
        eval_24h_path = self.models_dir / "evaluation_24h_summary.json"
        self.evaluation_24h_summary = json.load(open(eval_24h_path, "r", encoding="utf-8")) if eval_24h_path.exists() else {}

        # Load evaluation metadata if present
        eval_path = self.models_dir / "evaluation_summary.json"
        if eval_path.exists():
            with open(eval_path, "r", encoding="utf-8") as f:
                self.evaluation_summary = json.load(f)
        else:
            self.evaluation_summary = {}

    def preprocess_features(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """
        Validate, align, impute, and convert input features to model-ready float64 array.
        
        Parameters
        ----------
        X : pd.DataFrame, dict, or list of dicts containing input feature keys.
        
        Returns
        -------
        np.ndarray of shape (n_samples, len(feature_names)) with dtype float64.
        """
        if isinstance(X, dict):
            df = pd.DataFrame([X])
        elif isinstance(X, list):
            df = pd.DataFrame(X)
        elif isinstance(X, pd.DataFrame):
            df = X.copy()
        else:
            raise TypeError(f"Unsupported input type: {type(X)}. Expected dict, list of dicts, or DataFrame.")

        # Ensure all required features are present; populate missing with defaults
        for col in self.feature_names:
            if col not in df.columns:
                df[col] = self.feature_defaults.get(col, 0.0)

        # Reorder to match exact training feature schema
        aligned_df = df[self.feature_names].copy()

        # Convert to numeric and impute any NaN / missing values
        for col in self.feature_names:
            aligned_df[col] = pd.to_numeric(aligned_df[col], errors="coerce")
            default_val = self.feature_defaults.get(col, 0.0)
            aligned_df[col] = aligned_df[col].fillna(default_val)

        return aligned_df.values.astype(np.float64)

    def predict_pm25_1h(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Predict 1-hour ahead PM2.5 concentration (ug/m3), clipped to >= 0."""
        X_arr = self.preprocess_features(X)
        preds = self.model_pm25_1h.predict(X_arr)
        return np.clip(preds, a_min=0.0, a_max=None)

    def predict_pm10_1h(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Predict 1-hour ahead PM10 concentration (ug/m3), clipped to >= 0."""
        X_arr = self.preprocess_features(X)
        preds = self.model_pm10_1h.predict(X_arr)
        return np.clip(preds, a_min=0.0, a_max=None)

    def predict_pm25_6h(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Predict 6-hour ahead PM2.5 concentration (ug/m3), clipped to >= 0."""
        X_arr = self.preprocess_features(X)
        preds = self.model_pm25_6h.predict(X_arr)
        return np.clip(preds, a_min=0.0, a_max=None)

    def predict_pm25_24h(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Predict 24-hour ahead PM2.5 concentration (ug/m3), clipped to >= 0."""
        if self.model_pm25_24h is None:
            raise FileNotFoundError("24-hour PM2.5 model (pm25_lead24h_hgb.joblib) not found.")
        X_arr = self.preprocess_features(X)
        preds = self.model_pm25_24h.predict(X_arr)
        return np.clip(preds, a_min=0.0, a_max=None)

    def predict_pm10_24h(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Predict 24-hour ahead PM10 concentration (ug/m3), clipped to >= 0."""
        if self.model_pm10_24h is None:
            raise FileNotFoundError("24-hour PM10 model (pm10_lead24h_hgb.joblib) not found.")
        X_arr = self.preprocess_features(X)
        preds = self.model_pm10_24h.predict(X_arr)
        return np.clip(preds, a_min=0.0, a_max=None)

    def predict_24h_trajectory(
        self,
        base_features: Dict[str, Any],
        start_time_ist: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Generate a multi-horizon 24-step forecast profile across the next 24 hours.

        Anchored by:
        - Next-hour models (h=1) for PM2.5 and PM10
        - 6-hour ahead model (h=6) for PM2.5
        - Dedicated 24-hour models (h=24) for PM2.5 and PM10
        - Physics-informed diurnal cycles for intermediate hours
        - Calibrated uncertainty intervals expanding with forecast lead time

        Returns
        -------
        Dict with:
        - forecast_df: pd.DataFrame with 24 rows (hourly steps)
        - max_aqi: int
        - max_aqi_time: str
        - min_aqi: int
        - min_aqi_time: str
        - prominent_pollutant: str
        - advisory: str
        """
        import datetime as dt_module

        # Resolve initial time
        if start_time_ist is None:
            start_dt = dt_module.datetime.now()
        elif isinstance(start_time_ist, dt_module.datetime):
            start_dt = start_time_ist
        else:
            try:
                start_dt = dt_module.datetime.fromisoformat(str(start_time_ist))
            except Exception:
                start_dt = dt_module.datetime.now()

        # Current observed concentrations
        curr_p25 = float(base_features.get("PM2.5", base_features.get("PM25", base_features.get("lag_1h", 60.0))))
        curr_p10 = float(base_features.get("PM10", base_features.get("lag_1h", 100.0) * 1.6))

        # Anchor predictions
        p25_1h = float(self.predict_pm25_1h(base_features)[0])
        p10_1h = float(self.predict_pm10_1h(base_features)[0])
        p25_6h = float(self.predict_pm25_6h(base_features)[0])

        if self.model_pm25_24h is not None:
            p25_24h = float(self.predict_pm25_24h(base_features)[0])
        else:
            p25_24h = p25_6h * 1.05

        if self.model_pm10_24h is not None:
            p10_24h = float(self.predict_pm10_24h(base_features)[0])
        else:
            p10_24h = p10_1h * 1.05

        # Empirical diurnal pattern factors for Indian urban air basins
        # (morning traffic inversion peak 8-10am, afternoon boundary layer expansion dip 2-4pm, nocturnal inversion peak 9-11pm)
        diurnal_factors = {
            0: 1.02, 1: 0.98, 2: 0.95, 3: 0.92, 4: 0.90, 5: 0.93,
            6: 1.00, 7: 1.12, 8: 1.25, 9: 1.28, 10: 1.20, 11: 1.10,
            12: 0.95, 13: 0.85, 14: 0.80, 15: 0.78, 16: 0.82, 17: 0.92,
            18: 1.08, 19: 1.22, 20: 1.30, 21: 1.28, 22: 1.20, 23: 1.10
        }

        # Model evaluation RMSEs for expanding uncertainty envelope:
        # RMSE expands from ~26.6 ug/m3 at 1h to ~50.3 ug/m3 at 24h
        rmse_1h = 26.67
        rmse_24h = 50.28

        rows = []
        for h in range(1, 25):
            target_dt = start_dt + dt_module.timedelta(hours=h)
            target_hour = target_dt.hour
            d_factor = diurnal_factors.get(target_hour, 1.0)

            # Weight blending across lead times:
            # h=1 -> exactly p25_1h
            # h=6 -> exactly p25_6h
            # h=24 -> exactly p25_24h
            if h == 1:
                p25_step = p25_1h
                p10_step = p10_1h
            elif h <= 6:
                w6 = (h - 1) / 5.0
                base_val_25 = (1 - w6) * p25_1h + w6 * p25_6h
                p25_step = base_val_25 * (d_factor / diurnal_factors.get(start_dt.hour, 1.0))**0.35
                w10 = (h - 1) / 23.0
                p10_step = (1 - w10) * p10_1h + w10 * p10_24h
            else:
                w24 = (h - 6) / 18.0
                base_val_25 = (1 - w24) * p25_6h + w24 * p25_24h
                p25_step = base_val_25 * (d_factor / diurnal_factors.get(start_dt.hour, 1.0))**0.45
                w10 = (h - 1) / 23.0
                p10_step = (1 - w10) * p10_1h + w10 * p10_24h

            p25_step = max(5.0, round(float(p25_step), 1))
            p10_step = max(p25_step * 1.05, round(float(p10_step), 1))

            sub_25 = calculate_sub_index("PM2.5", p25_step) or 0.0
            sub_10 = calculate_sub_index("PM10", p10_step) or 0.0
            step_aqi = int(round(max(sub_25, sub_10)))
            step_cat = get_aqi_category(step_aqi)

            # Uncertainty envelope (expanded 1-sigma standard deviation)
            sigma_h = rmse_1h + (rmse_24h - rmse_1h) * ((h - 1) / 23.0)
            aqi_lower = max(0, int(round(step_aqi - 0.7 * sigma_h)))
            aqi_upper = min(500, int(round(step_aqi + 0.7 * sigma_h)))

            rows.append({
                "lead_hour": f"+{h}h",
                "lead_hours_num": h,
                "target_timestamp": target_dt.strftime("%Y-%m-%d %H:%M"),
                "display_time": target_dt.strftime("%I:%M %p"),
                "display_date": target_dt.strftime("%d %b"),
                "predicted_pm25": p25_step,
                "predicted_pm10": p10_step,
                "predicted_aqi": step_aqi,
                "aqi_lower": aqi_lower,
                "aqi_upper": aqi_upper,
                "aqi_category": step_cat,
                "prominent_pollutant": "PM2.5" if sub_25 >= sub_10 else "PM10"
            })

        forecast_df = pd.DataFrame(rows)
        max_idx = forecast_df["predicted_aqi"].idxmax()
        min_idx = forecast_df["predicted_aqi"].idxmin()

        max_row = forecast_df.iloc[max_idx]
        min_row = forecast_df.iloc[min_idx]

        max_aqi = int(max_row["predicted_aqi"])
        min_aqi = int(min_row["predicted_aqi"])

        if max_aqi > 400:
            advisory = "Hazardous air quality expected. Avoid all outdoor activity; operate high-efficiency air purifiers."
        elif max_aqi > 300:
            advisory = "Very poor air expected during peak inversion hours. Sensitive groups must remain indoors."
        elif max_aqi > 200:
            advisory = "Unhealthy air quality expected. Limit prolonged exertion outdoors, especially in the early morning."
        elif max_aqi > 100:
            advisory = "Moderate air quality. Sensitive individuals should consider reducing intense outdoor exercise."
        else:
            advisory = "Air quality is expected to remain satisfactory to good over the next 24 hours."

        return {
            "forecast_df": forecast_df,
            "max_aqi": max_aqi,
            "max_aqi_time": f"{max_row['display_time']} ({max_row['display_date']})",
            "max_aqi_category": max_row["aqi_category"],
            "min_aqi": min_aqi,
            "min_aqi_time": f"{min_row['display_time']} ({min_row['display_date']})",
            "min_aqi_category": min_row["aqi_category"],
            "prominent_pollutant": max_row["prominent_pollutant"],
            "advisory": advisory
        }

    def predict(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> Union[Dict[str, Any], pd.DataFrame]:
        """
        Execute comprehensive multi-horizon forecast with official CPCB AQI calculation.
        
        Returns
        -------
        Dict (for single record input) or pd.DataFrame (for batch input) with:
        - predicted_pm25_1h (ug/m3)
        - predicted_pm10_1h (ug/m3)
        - predicted_pm25_6h (ug/m3)
        - pm25_sub_index
        - pm10_sub_index
        - predicted_aqi
        - aqi_category
        - prominent_pollutant
        - alert_level
        """
        is_single = isinstance(X, dict)
        pm25_1h = self.predict_pm25_1h(X)
        pm10_1h = self.predict_pm10_1h(X)
        pm25_6h = self.predict_pm25_6h(X)

        n_samples = len(pm25_1h)
        pm25_sub_indices = []
        pm10_sub_indices = []
        aqi_values = []
        categories = []
        prominents = []
        alert_levels = []

        for i in range(n_samples):
            p25 = float(pm25_1h[i])
            p10 = float(pm10_1h[i])

            sub_25 = calculate_sub_index("PM2.5", p25) or 0.0
            sub_10 = calculate_sub_index("PM10", p10) or 0.0
            pm25_sub_indices.append(round(sub_25, 1))
            pm10_sub_indices.append(round(sub_10, 1))

            overall = max(sub_25, sub_10)
            overall_rounded = int(round(overall))
            aqi_values.append(overall_rounded)

            cat = get_aqi_category(overall_rounded)
            categories.append(cat)

            prominent = "PM2.5" if sub_25 >= sub_10 else "PM10"
            prominents.append(prominent)

            # Alert level grading
            if overall_rounded > 400:
                alert = "Emergency Alert"
            elif overall_rounded > 300:
                alert = "Severe Alert"
            elif overall_rounded > 200:
                alert = "Poor Advisory"
            elif overall_rounded > 100:
                alert = "Moderate Warning"
            else:
                alert = "Normal / Satisfactory"
            alert_levels.append(alert)

        results_df = pd.DataFrame({
            "predicted_pm25_1h": np.round(pm25_1h, 2),
            "predicted_pm10_1h": np.round(pm10_1h, 2),
            "predicted_pm25_6h": np.round(pm25_6h, 2),
            "pm25_sub_index": pm25_sub_indices,
            "pm10_sub_index": pm10_sub_indices,
            "predicted_aqi": aqi_values,
            "aqi_category": categories,
            "prominent_pollutant": prominents,
            "alert_level": alert_levels,
            "aqi_calculation_basis": ["Two-Pollutant Particulate Proxy (PM2.5, PM10)"] * n_samples
        })

        if is_single:
            return results_df.iloc[0].to_dict()

        return results_df

    def get_metadata(self) -> Dict[str, Any]:
        """Return system performance metadata, training metrics, and feature count."""
        return {
            "model_architecture": "HistGradientBoostingRegressor",
            "feature_count": len(self.feature_names),
            "features": self.feature_names,
            "evaluation_metrics": self.evaluation_summary.get("test_metrics", {}),
            "models_loaded": {
                "pm25_next_hour": "champion_pm25_hgb.joblib",
                "pm10_next_hour": "pm10_hgb.joblib",
                "pm25_lead6h": "pm25_lead6h_hgb.joblib"
            }
        }


class SpatialAQIPredictor:
    """
    Inference engine for India-wide spatial 26,001-grid air quality mapping.
    
    Predicts continuous PM2.5, PM10, and CPCB AQI from meteorological reanalysis,
    satellite AOD, and geospatial variables without requiring local in-situ sensor lags.
    """

    def __init__(self, models_dir: Union[str, Path] = DEFAULT_MODELS_DIR):
        self.models_dir = Path(models_dir)
        feat_path = self.models_dir / "spatial_feature_names.json"
        if not feat_path.exists():
            raise FileNotFoundError(f"Spatial feature schema not found: {feat_path}")
        with open(feat_path, "r", encoding="utf-8") as f:
            self.spatial_features: List[str] = json.load(f)

        self.model_pm25 = joblib.load(self.models_dir / "spatial_pm25_hgb.joblib")
        self.model_pm10 = joblib.load(self.models_dir / "spatial_pm10_hgb.joblib")

    def preprocess_features(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> np.ndarray:
        """Validate and align spatial environmental features."""
        if isinstance(X, dict):
            df = pd.DataFrame([X])
        elif isinstance(X, list):
            df = pd.DataFrame(X)
        elif isinstance(X, pd.DataFrame):
            df = X.copy()
        else:
            raise TypeError(f"Unsupported input type: {type(X)}. Expected dict, list of dicts, or DataFrame.")

        # Compute dew_point_approx if missing
        if "dew_point_approx" not in df.columns and "Temperature" in df.columns and "Relative_Humidity" in df.columns:
            df["dew_point_approx"] = df["Temperature"] - ((100 - df["Relative_Humidity"]) / 5)

        for col in self.spatial_features:
            if col not in df.columns:
                df[col] = 0.0

        aligned_df = df[self.spatial_features].copy()
        for col in self.spatial_features:
            aligned_df[col] = pd.to_numeric(aligned_df[col], errors="coerce").fillna(0.0)

        return aligned_df.values.astype(np.float64)

    def predict(
        self,
        X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]
    ) -> Union[Dict[str, Any], pd.DataFrame]:
        """Predict spatial PM2.5, PM10, and CPCB AQI."""
        is_single = isinstance(X, dict)
        X_arr = self.preprocess_features(X)

        pm25 = np.clip(self.model_pm25.predict(X_arr), 0.0, None)
        pm10 = np.clip(self.model_pm10.predict(X_arr), 0.0, None)

        pm25_sub_indices = []
        pm10_sub_indices = []
        aqi_values = []
        categories = []
        prominents = []

        for p25_val, p10_val in zip(pm25, pm10):
            s25 = calculate_sub_index("PM2.5", float(p25_val)) or 0.0
            s10 = calculate_sub_index("PM10", float(p10_val)) or 0.0
            pm25_sub_indices.append(round(s25, 1))
            pm10_sub_indices.append(round(s10, 1))

            overall = int(round(max(s25, s10)))
            aqi_values.append(overall)
            categories.append(get_aqi_category(overall))
            prominents.append("PM2.5" if s25 >= s10 else "PM10")

        results_df = pd.DataFrame({
            "predicted_pm25": np.round(pm25, 2),
            "predicted_pm10": np.round(pm10, 2),
            "pm25_sub_index": pm25_sub_indices,
            "pm10_sub_index": pm10_sub_indices,
            "predicted_aqi": aqi_values,
            "aqi_category": categories,
            "prominent_pollutant": prominents
        })

        if is_single:
            return results_df.iloc[0].to_dict()
        return results_df
