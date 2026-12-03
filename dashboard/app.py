"""
dashboard/app.py
================
VayuDrishti (वायु दृष्टि): India-Wide Air Quality Intelligence Platform.

Enterprise-Grade Geospatial Visualization & Multi-Horizon AQI Forecasting System
Built with Streamlit, PyDeck (Deck.gl), Plotly, DuckDB, and Scikit-Learn.

Sections:
- A. 🇮🇳 National AQI Overview
- B. 🗺️ Interactive India-Wide AQI Map (Deck.gl / PyDeck)
- C. 📈 Multi-Horizon AQI Forecasting
- D. 📍 All-India Monitoring Station Network
- E. 🧪 What-If Atmospheric Simulator
- F. 🌐 Spatial Uncertainty Explorer
- G. 📊 Model Performance & Explainability
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

import duckdb
import joblib
import numpy as np
import pandas as pd
import pydeck as pdk
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.models.predict import AQIPredictor, SpatialAQIPredictor
from src.features.aqi_calculator import get_aqi_category, calculate_sub_index
from src.data_collection.live_cpcb_collector import LiveCPCBCollector
from dashboard.live_city_section import render_live_city_section

# ==============================================================================
# STREAMLIT PAGE CONFIGURATION & CUSTOM CSS
# ==============================================================================

st.set_page_config(
    page_title="VayuDrishti | India Air Quality Intelligence Platform",
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End Styling
st.markdown("""
<style>
    /* Global Typography & Palette */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Sleek Metric Container */
    .metric-card {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
        margin-bottom: 12px;
    }
    
    .metric-value {
        font-size: 26px;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 13px;
        font-weight: 500;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }
    
    .metric-delta {
        font-size: 12px;
        font-weight: 600;
        margin-top: 4px;
    }

    /* CPCB Category Badges */
    .badge-cpcb {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .badge-good { background-color: #009640; color: #ffffff; }
    .badge-satisfactory { background-color: #50b848; color: #ffffff; }
    .badge-moderate { background-color: #fed330; color: #1e293b; }
    .badge-poor { background-color: #f39c12; color: #ffffff; }
    .badge-very-poor { background-color: #e74c3c; color: #ffffff; }
    .badge-severe { background-color: #8e44ad; color: #ffffff; }

    /* Alert Banner Container */
    .alert-banner {
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 18px;
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .alert-emergency { background: rgba(142, 68, 173, 0.15); border-left: 5px solid #8e44ad; color: #e9d5ff; }
    .alert-severe { background: rgba(231, 76, 60, 0.15); border-left: 5px solid #e74c3c; color: #fecaca; }
    .alert-poor { background: rgba(243, 156, 18, 0.15); border-left: 5px solid #f39c12; color: #fef08a; }
    .alert-moderate { background: rgba(254, 211, 48, 0.15); border-left: 5px solid #fed330; color: #fef9c3; }
    .alert-good { background: rgba(0, 150, 64, 0.15); border-left: 5px solid #009640; color: #bbf7d0; }

    /* Scientific Transparency Callout */
    .sci-disclosure {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 12px;
        color: #94a3b8;
        line-height: 1.5;
        margin-top: 15px;
    }

    /* Legend Bar */
    .legend-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        padding: 10px 14px;
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        margin-bottom: 12px;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        color: #cbd5e1;
        font-weight: 500;
    }
    .legend-color {
        width: 14px;
        height: 14px;
        border-radius: 3px;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# CPCB AQI COLOR UTILITIES
# ==============================================================================

CPCB_COLOR_MAP = {
    "Good": [0, 150, 64, 180],
    "Satisfactory": [80, 184, 72, 180],
    "Moderate": [254, 211, 48, 180],
    "Poor": [243, 156, 18, 180],
    "Very Poor": [231, 76, 60, 180],
    "Severe": [142, 68, 173, 200]
}

CPCB_HEX_MAP = {
    "Good": "#009640",
    "Satisfactory": "#50b848",
    "Moderate": "#fed330",
    "Poor": "#f39c12",
    "Very Poor": "#e74c3c",
    "Severe": "#8e44ad"
}

def get_cpcb_color_rgba(category: str) -> List[int]:
    """Return RGBA integer list for Deck.gl rendering."""
    return CPCB_COLOR_MAP.get(category, [140, 140, 140, 180])

def get_uncertainty_color_rgba(std_val: float) -> List[int]:
    """Color ramp for spatial prediction uncertainty (std dev in ug/m3)."""
    if std_val < 3.0:
        return [20, 184, 166, 180]    # Teal / Low Uncertainty
    elif std_val < 5.0:
        return [34, 197, 94, 180]    # Green / Moderate-Low
    elif std_val < 8.0:
        return [234, 179, 8, 180]    # Amber / Moderate
    elif std_val < 12.0:
        return [249, 115, 22, 190]   # Orange / Elevated
    else:
        return [225, 29, 72, 210]    # Crimson / High Uncertainty

# ==============================================================================
# DATA & MODEL LOADING FUNCTIONS (CACHED)
# ==============================================================================

@st.cache_resource
def load_predictors() -> Tuple[AQIPredictor, SpatialAQIPredictor]:
    """Load Scikit-learn inference engines."""
    predictor = AQIPredictor(models_dir=PROJECT_ROOT / "models")
    spatial_predictor = SpatialAQIPredictor(models_dir=PROJECT_ROOT / "models")
    return predictor, spatial_predictor

@st.cache_resource
def load_live_collector() -> LiveCPCBCollector:
    """Load Live CPCB and Open Government Data acquisition collector."""
    return LiveCPCBCollector()

@st.cache_data
def load_latest_station_records() -> pd.DataFrame:
    """
    Fetch the latest valid observation for each of the 13 benchmark CAAQMS stations
    and compute live model forecasts.
    """
    con = duckdb.connect()
    path = PROJECT_ROOT / "data/processed/station_hourly_feature_store.parquet"
    
    # Extract latest chronological row per station using window partition
    query = f"""
    WITH ranked AS (
        SELECT *,
               ROW_NUMBER() OVER (PARTITION BY station_id ORDER BY timestamp_ist DESC) as rn
        FROM read_parquet('{path}')
    )
    SELECT * EXCLUDE (rn)
    FROM ranked
    WHERE rn = 1
    ORDER BY city
    """
    df = con.execute(query).fetchdf()
    con.close()
    return df

@st.cache_data
def load_station_timeseries(station_id: str, limit_hours: int = 48) -> pd.DataFrame:
    """Fetch recent historical hourly trajectory for a given station."""
    con = duckdb.connect()
    path = PROJECT_ROOT / "data/processed/station_hourly_feature_store.parquet"
    query = f"""
    SELECT 
        timestamp_ist, station_id, station_name, city, state,
        PM25 as pm25, PM10 as pm10,
        Temperature, Relative_Humidity, Wind_Speed, PBL_Height,
        ventilation_index, AOD
    FROM read_parquet('{path}')
    WHERE station_id = '{station_id}'
    ORDER BY timestamp_ist DESC
    LIMIT {limit_hours}
    """
    df = con.execute(query).fetchdf()
    con.close()
    return df.sort_values("timestamp_ist").reset_index(drop=True)

@st.cache_data
def load_spatial_grid_predictions(season: str) -> pd.DataFrame:
    """
    Load precomputed 26,001 grid predictions joined with ensemble spatial uncertainty.
    """
    sp_path = PROJECT_ROOT / "data/processed/spatial_aqi_predictions.parquet"
    unc_path = PROJECT_ROOT / "experiments/phase7/predictions/spatial_uncertainty_predictions.parquet"
    
    con = duckdb.connect()
    query = f"""
    SELECT 
        s.season,
        s.latitude,
        s.longitude,
        ROUND(s.predicted_pm25, 1) as predicted_pm25,
        ROUND(s.predicted_pm10, 1) as predicted_pm10,
        s.predicted_aqi,
        s.aqi_category,
        s.prominent_pollutant,
        ROUND(s.ventilation_index, 0) as ventilation_index,
        ROUND(s.PBL_Height, 0) as PBL_Height,
        ROUND(u.spatial_std_pm25, 2) as spatial_std_pm25,
        ROUND(u.spatial_variance_pm25, 2) as spatial_variance_pm25
    FROM read_parquet('{sp_path}') s
    JOIN read_parquet('{unc_path}') u
      ON s.season = u.season AND s.latitude = u.latitude AND s.longitude = u.longitude
    WHERE s.season = '{season}'
    """
    df = con.execute(query).fetchdf()
    con.close()
    
    # Assign color codes for Deck.gl
    df["color_rgba"] = df["aqi_category"].apply(get_cpcb_color_rgba)
    df["unc_color_rgba"] = df["spatial_std_pm25"].apply(get_uncertainty_color_rgba)
    return df

@st.cache_data
def load_all_season_summaries() -> pd.DataFrame:
    """Load national statistics across all 4 seasons."""
    sp_path = PROJECT_ROOT / "data/processed/spatial_aqi_predictions.parquet"
    con = duckdb.connect()
    summary = con.execute(f"""
    SELECT 
        season,
        COUNT(*) as grid_cells,
        ROUND(AVG(predicted_pm25), 1) AS mean_pm25,
        ROUND(AVG(predicted_pm10), 1) AS mean_pm10,
        ROUND(AVG(predicted_aqi), 1) AS mean_aqi,
        MIN(predicted_aqi) AS min_aqi,
        MAX(predicted_aqi) AS max_aqi,
        ROUND(AVG(ventilation_index), 0) AS mean_vi
    FROM read_parquet('{sp_path}')
    GROUP BY season
    ORDER BY mean_aqi DESC
    """).fetchdf()
    con.close()
    return summary

@st.cache_data
def load_model_benchmark_metrics() -> List[Dict[str, Any]]:
    """Load Phase 7 comprehensive model comparison metrics."""
    metrics_path = PROJECT_ROOT / "experiments/phase7/metrics/model_comparison_metrics.json"
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

@st.cache_data
def load_test_predictions_sample(sample_size: int = 3000) -> pd.DataFrame:
    """Load test set predictions with Monte Carlo uncertainty."""
    unc_path = PROJECT_ROOT / "experiments/phase7/predictions/pm25_uncertainty.parquet"
    con = duckdb.connect()
    df = con.execute(f"""
    SELECT 
        station_id, timestamp_utc,
        actual_pm25, predictive_mean, predictive_std,
        lower_95_bound, upper_95_bound,
        ROUND(actual_pm25 - predictive_mean, 2) as residual
    FROM read_parquet('{unc_path}')
    ORDER BY timestamp_utc DESC
    LIMIT {sample_size}
    """).fetchdf()
    con.close()
    return df

@st.cache_data
def load_feature_importances() -> pd.DataFrame:
    """Load Random Forest feature importances from Phase 7."""
    rf_path = PROJECT_ROOT / "experiments/phase7/models/random_forest_pm25.joblib"
    feat_path = PROJECT_ROOT / "models/feature_names.json"
    
    if rf_path.exists() and feat_path.exists():
        rf = joblib.load(rf_path)
        with open(feat_path, "r", encoding="utf-8") as f:
            feat_names = json.load(f)
        df = pd.DataFrame({
            "Feature": feat_names,
            "Importance": rf.feature_importances_
        }).sort_values("Importance", ascending=False).head(15)
        return df
    return pd.DataFrame()

@st.cache_data
def load_hcho_grid_data(season: str) -> pd.DataFrame:
    """Load 26,001 grid cells with TROPOMI HCHO observations and anomalies."""
    p = PROJECT_ROOT / "data/processed/hcho/hcho_seasonal_grid.parquet"
    if not p.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    df = con.execute(f"""
    SELECT 
        latitude, longitude, elevation_m, NDVI, LULC_class, population_density_2025,
        season, season_code, tropospheric_HCHO_column_number_density,
        hcho_umol_m2, hcho_1e15_molec_cm2, qa_value, hcho_available,
        FRP_MW, potential_source_category,
        baseline_mean, baseline_std, z_score, is_anomaly, cluster_id
    FROM read_parquet('{p}')
    WHERE season = '{season}'
    """).fetchdf()
    con.close()
    return df

@st.cache_data
def load_hcho_clusters_data(season: Optional[str] = None) -> pd.DataFrame:
    """Load DBSCAN hotspot cluster summaries."""
    p = PROJECT_ROOT / "data/processed/hcho/hcho_hotspot_clusters.parquet"
    if not p.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{p}')"
    if season:
        q += f" WHERE season = '{season}'"
    q += " ORDER BY rank_score DESC"
    df = con.execute(q).fetchdf()
    con.close()
    return df

@st.cache_data
def load_hcho_lag_data() -> pd.DataFrame:
    """Load FRP-HCHO lag cross-correlation results."""
    p = PROJECT_ROOT / "data/processed/hcho/frp_lag_analysis.parquet"
    if not p.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM read_parquet('{p}')").fetchdf()
    con.close()
    return df

@st.cache_data
def load_hcho_trajectories() -> pd.DataFrame:
    """Load 48h backward kinematic trajectories."""
    p = PROJECT_ROOT / "data/processed/hcho/hcho_backward_trajectories.parquet"
    if not p.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM read_parquet('{p}')").fetchdf()
    con.close()
    return df

def get_hcho_conc_rgba(val: float) -> List[int]:
    """Color ramp for HCHO column concentration (umol/m2)."""
    if np.isnan(val):
        return [50, 50, 50, 40]
    elif val < 50.0:
        return [56, 189, 248, 170]   # Sky Blue / Background
    elif val < 90.0:
        return [34, 197, 94, 180]    # Green / Moderate
    elif val < 130.0:
        return [245, 158, 11, 190]   # Amber / Elevated
    elif val < 180.0:
        return [249, 115, 22, 210]   # Orange / High
    else:
        return [225, 29, 72, 230]    # Crimson / Extreme Hotspot

def get_hcho_anomaly_rgba(z: float) -> List[int]:
    """Color ramp for HCHO standardized anomaly Z-score."""
    if np.isnan(z) or z < 1.5:
        return [51, 65, 85, 120]     # Dark Slate / Normal Baseline
    elif z < 2.0:
        return [234, 179, 8, 180]    # Yellow / Elevated
    elif z < 2.5:
        return [249, 115, 22, 210]   # Orange / Positive Anomaly
    elif z < 3.0:
        return [239, 68, 68, 225]    # Bright Red / Strong Anomaly
    else:
        return [168, 85, 247, 240]   # Electric Purple / Extreme Hotspot

HCHO_CLUSTER_PALETTE = [
    [239, 68, 68, 220],   # Red
    [59, 130, 246, 220],  # Blue
    [16, 185, 129, 220],  # Emerald
    [245, 158, 11, 220],  # Amber
    [168, 85, 247, 220],  # Purple
    [236, 72, 153, 220],  # Pink
    [20, 184, 166, 220],  # Teal
    [249, 115, 22, 220]   # Orange
]

def get_cluster_rgba(cid: int) -> List[int]:
    """Color code distinct DBSCAN spatial clusters."""
    if cid == -1:
        return [71, 85, 105, 90]  # Noise
    return HCHO_CLUSTER_PALETTE[cid % len(HCHO_CLUSTER_PALETTE)]

# Initialize models and baseline data
predictor, spatial_predictor = load_predictors()
station_latest_df = load_latest_station_records()

# Precompute forecasts for all 13 stations
station_forecasts_list = []
for _, row in station_latest_df.iterrows():
    f = predictor.predict(row.to_dict())
    station_forecasts_list.append({
        "station_id": row["station_id"],
        "station_name": row["station_name"],
        "city": row["city"],
        "state": row["state"],
        "latitude": row["latitude"],
        "longitude": row["longitude"],
        "timestamp_ist": row["timestamp_ist"],
        "observed_pm25": row["PM25"],
        "observed_pm10": row["PM10"],
        "predicted_pm25_1h": f["predicted_pm25_1h"],
        "predicted_pm10_1h": f["predicted_pm10_1h"],
        "predicted_pm25_6h": f["predicted_pm25_6h"],
        "pm25_sub_index": f["pm25_sub_index"],
        "pm10_sub_index": f["pm10_sub_index"],
        "predicted_aqi": f["predicted_aqi"],
        "aqi_category": f["aqi_category"],
        "prominent_pollutant": f["prominent_pollutant"],
        "alert_level": f["alert_level"],
        "color_rgba": get_cpcb_color_rgba(f["aqi_category"])
    })
network_summary_df = pd.DataFrame(station_forecasts_list)

# ==============================================================================
# SIDEBAR NAVIGATION & SYSTEM ARCHITECTURE DISCLOSURE
# ==============================================================================

with st.sidebar:
    st.markdown("## 🌫️ **VayuDrishti**")
    st.markdown("<p style='color:#94a3b8; font-size:13px; margin-top:-10px;'>Air Quality Intelligence & Forecasting Platform</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Navigation Radio
    selected_section = st.radio(
        "Navigation Module:",
        [
            "🇮🇳 National AQI Overview",
            "🗺️ India-Wide AQI Map (Deck.gl)",
            "🏙️ Live City AQI & 24-Hour Forecast",
            "📈 Multi-Horizon Forecast",
            "📍 Monitoring Station Network",
            "🧪 What-If Atmospheric Simulator",
            "🌐 Spatial Uncertainty Explorer",
            "📊 Model Benchmarks & Explainability",
            "🛰️ HCHO Hotspot Intelligence"
        ],
        index=2  # Default to Live City AQI & 24-Hour Forecast
    )
    
    st.markdown("---")
    
    # Persistent Station Selector for focused inspection
    st.markdown("### 🎯 Benchmark Station Focus")
    station_options = {
        f"{r['city']} - {r['station_name']}": r["station_id"]
        for _, r in network_summary_df.sort_values("city").iterrows()
    }
    selected_station_label = st.selectbox(
        "Select Active Station:",
        list(station_options.keys()),
        index=3  # Default to DTU Delhi
    )
    active_station_id = station_options[selected_station_label]
    active_station_rec = network_summary_df[network_summary_df["station_id"] == active_station_id].iloc[0]
    
    st.markdown("---")
    st.markdown("### 🔬 Scientific Data Basis")
    st.markdown("""
    <div class='sci-disclosure'>
        <b>Platform Protocol:</b><br/>
        • <b>Telemetry:</b> CPCB CAAQMS Verified Ground Truth (2024–2026 Archive Replay)<br/>
        • <b>Network:</b> 13 Continuous Ambient Monitoring Stations<br/>
        • <b>Spatial Grid:</b> 26,001 Cells across India (0.1° × 0.1°)<br/>
        • <b>AQI Basis:</b> CPCB Two-Pollutant Particulate Proxy (PM2.5 & PM10)<br/>
        • <b>Inference:</b> HistGradientBoosting, Random Forest, XGBoost & CNN-LSTM<br/>
        • <b>HCHO Monitoring:</b> Sentinel-5P TROPOMI Tropospheric Column Density (Level-2/3 DOAS)
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# SECTION A: NATIONAL AQI OVERVIEW
# ==============================================================================

if selected_section == "🇮🇳 National AQI Overview":
    st.title("🇮🇳 National Air Quality Overview")
    st.markdown(
        "Synoptic state of ambient air quality across the Indian subcontinent based on "
        "verified ground-truth CAAQMS networks and high-resolution spatial environmental reanalysis."
    )
    
    # Key Metrics Row
    m1, m2, m3, m4, m5 = st.columns(5)
    avg_pm25 = network_summary_df["observed_pm25"].dropna().mean()
    avg_pm10 = network_summary_df["observed_pm10"].dropna().mean()
    avg_aqi = network_summary_df["predicted_aqi"].mean()
    net_cat = get_aqi_category(int(round(avg_aqi)))
    
    with m1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>National Mean PM2.5</div>
            <div class='metric-value'>{avg_pm25:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#38bdf8;'>In-situ Station Avg</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>National Mean PM10</div>
            <div class='metric-value'>{avg_pm10:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#38bdf8;'>In-situ Station Avg</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Network Forecast AQI</div>
            <div class='metric-value'>{avg_aqi:.0f}</div>
            <div class='metric-delta'><span class='badge-cpcb badge-{net_cat.lower().replace(" ", "-")}'>{net_cat}</span></div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Benchmark Stations</div>
            <div class='metric-value'>13</div>
            <div class='metric-delta' style='color:#94a3b8;'>8 States & UTs</div>
        </div>
        """, unsafe_allow_html=True)
    with m5:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Spatial Grid Cells</div>
            <div class='metric-value'>26,001</div>
            <div class='metric-delta' style='color:#38bdf8;'>0.1° Resolution</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Best & Worst Monitored Stations
    sorted_network = network_summary_df.sort_values("predicted_aqi")
    best_station = sorted_network.iloc[0]
    worst_station = sorted_network.iloc[-1]
    
    bw_col1, bw_col2 = st.columns(2)
    with bw_col1:
        st.markdown(f"""
        <div style='background:#1e293b; border-left: 6px solid #009640; border-radius:8px; padding:16px;'>
            <div style='color:#86efac; font-weight:700; font-size:14px;'>🌿 LOWEST MONITORED AQI (CLEANEST)</div>
            <h3 style='margin:4px 0 8px 0; color:#f8fafc;'>{best_station['city']} – {best_station['station_name']}</h3>
            <p style='color:#94a3b8; font-size:13px; margin:0;'>
                <b>State:</b> {best_station['state']} | <b>Observed PM2.5:</b> {best_station['observed_pm25']:.1f} μg/m³<br/>
                <b>Predicted AQI:</b> <span style='font-size:18px; font-weight:700; color:#86efac;'>{best_station['predicted_aqi']}</span> 
                <span class='badge-cpcb badge-{best_station['aqi_category'].lower().replace(" ", "-")}'>{best_station['aqi_category']}</span>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
    with bw_col2:
        st.markdown(f"""
        <div style='background:#1e293b; border-left: 6px solid #8e44ad; border-radius:8px; padding:16px;'>
            <div style='color:#d8b4fe; font-weight:700; font-size:14px;'>🚨 HIGHEST MONITORED AQI (MOST POLLUTED)</div>
            <h3 style='margin:4px 0 8px 0; color:#f8fafc;'>{worst_station['city']} – {worst_station['station_name']}</h3>
            <p style='color:#94a3b8; font-size:13px; margin:0;'>
                <b>State:</b> {worst_station['state']} | <b>Observed PM2.5:</b> {worst_station['observed_pm25']:.1f} μg/m³<br/>
                <b>Predicted AQI:</b> <span style='font-size:18px; font-weight:700; color:#d8b4fe;'>{worst_station['predicted_aqi']}</span> 
                <span class='badge-cpcb badge-{worst_station['aqi_category'].lower().replace(" ", "-")}'>{worst_station['aqi_category']}</span>
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    # Visual Analytics: Station Distribution & Seasonal Grid Comparison
    chart_c1, chart_c2 = st.columns([1, 1.2])
    
    with chart_c1:
        st.markdown("#### Station Network Category Breakdown")
        cat_counts = network_summary_df["aqi_category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        
        fig_donut = px.pie(
            cat_counts,
            names="Category",
            values="Count",
            hole=0.55,
            color="Category",
            color_discrete_map=CPCB_HEX_MAP
        )
        fig_donut.update_layout(
            template="plotly_dark",
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_donut, use_container_width=True)
        
    with chart_c2:
        st.markdown("#### National Seasonal Mean AQI (26,001 Grids)")
        season_df = load_all_season_summaries()
        
        fig_season = px.bar(
            season_df,
            x="season",
            y="mean_aqi",
            color="mean_aqi",
            color_continuous_scale=["#50b848", "#fed330", "#f39c12", "#e74c3c"],
            text="mean_aqi",
            labels={"mean_aqi": "National Mean AQI", "season": "Season"}
        )
        fig_season.update_layout(
            template="plotly_dark",
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False
        )
        fig_season.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        st.plotly_chart(fig_season, use_container_width=True)

    # Methodological Distinction Card
    st.markdown("---")
    st.markdown("#### 🔬 Methodological Architecture & Data Distinction")
    arch1, arch2, arch3 = st.columns(3)
    with arch1:
        st.markdown("""
        <div class='metric-card'>
            <div style='color:#38bdf8; font-weight:700; font-size:14px; margin-bottom:6px;'>1. In-Situ Observations</div>
            <p style='color:#cbd5e1; font-size:13px; line-height:1.5; margin:0;'>
                Direct, beta-attenuation monitor observations from 13 CPCB CAAQMS stations. These constitute authentic ground-truth benchmark targets for supervised model training.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with arch2:
        st.markdown("""
        <div class='metric-card'>
            <div style='color:#38bdf8; font-weight:700; font-size:14px; margin-bottom:6px;'>2. Station-Hourly ML Forecasts</div>
            <p style='color:#cbd5e1; font-size:13px; line-height:1.5; margin:0;'>
                Multi-horizon forecasts (T+1h, T+6h) powered by HistGradientBoosting incorporating autoregressive concentration lags (1h, 2h, 3h, 24h), local ERA5 meteorology, and ventilation indices.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with arch3:
        st.markdown("""
        <div class='metric-card'>
            <div style='color:#38bdf8; font-weight:700; font-size:14px; margin-bottom:6px;'>3. Spatial Grid Generalization</div>
            <p style='color:#cbd5e1; font-size:13px; line-height:1.5; margin:0;'>
                Continuous geospatial inference across all 26,001 grid cells (0.1° × 0.1°) across India driven by satellite AOD, reanalysis meteorology, elevation, and population density without local sensor lags.
            </p>
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# SECTION B: INTERACTIVE INDIA-WIDE AQI MAP (DECK.GL / PYDECK) – CENTERPIECE!
# ==============================================================================

elif selected_section == "🗺️ India-Wide AQI Map (Deck.gl)":
    st.title("🗺️ Interactive India-Wide AQI Surface Map")
    st.markdown(
        "Continuous geospatial air quality surface across **26,001 grid cells (0.1° × 0.1° resolution)** "
        "covering the entirety of the Republic of India. Rendered via WebGL Deck.gl."
    )
    
    # Filter Controls Toolbar
    f_c1, f_c2, f_c3, f_c4 = st.columns([1.5, 2.5, 1.5, 1.5])
    
    with f_c1:
        sel_season = st.selectbox(
            "Synoptic Season:",
            ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"],
            index=0
        )
    with f_c2:
        sel_categories = st.multiselect(
            "Filter AQI Categories:",
            ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"],
            default=["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
        )
    with f_c3:
        show_stations = st.checkbox("Overlay 13 CAAQMS Stations", value=True)
    with f_c4:
        grid_point_radius = st.slider("Grid Radius (m):", min_value=4000, max_value=12000, value=7500, step=500)
    
    # Load and filter spatial dataset
    spatial_df = load_spatial_grid_predictions(sel_season)
    if sel_categories:
        filtered_spatial_df = spatial_df[spatial_df["aqi_category"].isin(sel_categories)].copy()
    else:
        filtered_spatial_df = spatial_df.copy()
        
    # Legend Bar
    st.markdown("""
    <div class='legend-container'>
        <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>CPCB NAAQS Legend:</span>
        <div class='legend-item'><div class='legend-color' style='background:#009640;'></div> Good (0–50)</div>
        <div class='legend-item'><div class='legend-color' style='background:#50b848;'></div> Satisfactory (51–100)</div>
        <div class='legend-item'><div class='legend-color' style='background:#fed330;'></div> Moderate (101–200)</div>
        <div class='legend-item'><div class='legend-color' style='background:#f39c12;'></div> Poor (201–300)</div>
        <div class='legend-item'><div class='legend-color' style='background:#e74c3c;'></div> Very Poor (301–400)</div>
        <div class='legend-item'><div class='legend-color' style='background:#8e44ad;'></div> Severe (>400)</div>
        <div class='legend-item' style='margin-left:14px;'><div class='legend-color' style='background:#00e5ff; border:1px solid #ffffff;'></div> CAAQMS Station</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Map layers configuration
    layers = []
    
    # Layer 1: Spatial Grid Layer (26,001 points)
    grid_layer = pdk.Layer(
        "ScatterplotLayer",
        data=filtered_spatial_df,
        get_position=["longitude", "latitude"],
        get_fill_color="color_rgba",
        get_radius=grid_point_radius,
        pickable=True,
        opacity=0.75,
        stroked=False,
        auto_highlight=True
    )
    layers.append(grid_layer)
    
    # Layer 2: Station Overlay Layer
    if show_stations:
        station_overlay_df = network_summary_df.copy()
        station_overlay_df["station_marker_color"] = [[0, 229, 255, 240]] * len(station_overlay_df)
        station_layer = pdk.Layer(
            "ScatterplotLayer",
            data=station_overlay_df,
            get_position=["longitude", "latitude"],
            get_fill_color="station_marker_color",
            get_line_color=[255, 255, 255, 255],
            get_line_width=3,
            stroked=True,
            get_radius=28000,
            pickable=True,
            auto_highlight=True
        )
        layers.append(station_layer)
        
    # PyDeck View & Deck Object
    view_state = pdk.ViewState(
        latitude=22.8,
        longitude=79.6,
        zoom=4.2,
        pitch=0,
        bearing=0
    )
    
    tooltip_html = """
    <div style="font-family: sans-serif; padding: 10px; font-size: 13px; line-height: 1.5;">
        <div style="font-size: 14px; font-weight: bold; color: #38bdf8; margin-bottom: 4px;">
            {city} {station_name}
        </div>
        <div style="color: #cbd5e1; margin-bottom: 4px;">
            <b>Coordinates:</b> {latitude}°N, {longitude}°E
        </div>
        <hr style="border: 0.5px solid #334155; margin: 6px 0;" />
        <div><b>Predicted AQI:</b> <span style="font-size: 15px; font-weight: bold; color: #f8fafc;">{predicted_aqi}</span> ({aqi_category})</div>
        <div><b>Predicted PM2.5:</b> {predicted_pm25} μg/m³</div>
        <div><b>Predicted PM10:</b> {predicted_pm10} μg/m³</div>
        <div><b>Dominant Pollutant:</b> {prominent_pollutant}</div>
        <div><b>Spatial Uncertainty (σ):</b> ±{spatial_std_pm25} μg/m³</div>
    </div>
    """
    
    deck = pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={"html": tooltip_html, "style": {"backgroundColor": "#0f172a", "color": "#f8fafc", "border": "1px solid #38bdf8", "borderRadius": "8px"}}
    )
    
    st.pydeck_chart(deck, height=650)
    
    # Map Context & Synoptic Meteorology Insights
    st.markdown(f"**Showing {len(filtered_spatial_df):,} of {len(spatial_df):,} grid cells** for **{sel_season}** season across India.")
    
    with st.expander("📚 Synoptic Atmospheric Meteorology & Seasonal Dynamics"):
        st.markdown("""
        - **Winter Synoptic Pooling:** The Indo-Gangetic Basin (Punjab, Haryana, Delhi, Uttar Pradesh, Bihar) exhibits shallow planetary boundary layers (PBL < 400 m) and calm surface winds (< 1.5 m/s). This forms severe nocturnal thermal inversions that trap primary and secondary particulates, causing regional AQI to surge into the *Very Poor* and *Severe* categories.
        - **Monsoon Tropospheric Cleansing:** Strong southwesterly maritime winds, convective mixing heights exceeding 1,800 m, and persistent wet scavenging by precipitation flush particulates across the entire subcontinent, driving national AQI into the *Good* and *Satisfactory* bands.
        - **Pre-Monsoon Mineral Dust Advection:** Long-range transport of coarse crustal dust particles from the Thar Desert and Arabian Peninsula elevates PM10 across Northwest India while PM2.5 remains comparatively moderate.
        - **Scientific Disclosure:** This interactive map visualizes 4 synoptic seasonal surfaces modeled from ERA5 reanalysis and MODIS AOD, not unverified live real-time telemetry.
        """)

# ==============================================================================
# SECTION LIVE: LIVE CITY AQI & 24-HOUR FORECAST
# ==============================================================================

elif selected_section == "🏙️ Live City AQI & 24-Hour Forecast":
    live_collector = load_live_collector()
    render_live_city_section(live_collector, predictor, network_summary_df)

# ==============================================================================
# SECTION C: MULTI-HORIZON AQI FORECASTING
# ==============================================================================

elif selected_section == "📈 Multi-Horizon Forecast":
    st.title("📈 Multi-Horizon Station-Hourly AQI Forecasting")
    st.markdown(f"**Target Station:** `{active_station_rec['station_name']}` | **City:** `{active_station_rec['city']}`, `{active_station_rec['state']}`")
    st.markdown(f"**Latest Verified Observation Timestamp:** `{active_station_rec['timestamp_ist']}`")
    
    # Dynamic Alert Banner
    aqi_val = active_station_rec["predicted_aqi"]
    cat = active_station_rec["aqi_category"]
    
    if aqi_val > 400:
        st.markdown(f"""
        <div class='alert-banner alert-emergency'>
            <span style='font-size:24px;'>🚨</span>
            <div><b>EMERGENCY HEALTH ALERT (AQI {aqi_val} - Severe):</b> Severe particulate saturation. High health risk for entire population. Stay indoors and avoid physical exertion.</div>
        </div>
        """, unsafe_allow_html=True)
    elif aqi_val > 300:
        st.markdown(f"""
        <div class='alert-banner alert-severe'>
            <span style='font-size:24px;'>⚠️</span>
            <div><b>VERY POOR AIR QUALITY WARNING (AQI {aqi_val} - Very Poor):</b> Respiratory illness on prolonged exposure. Sensitive groups and children must wear N95 filtration masks.</div>
        </div>
        """, unsafe_allow_html=True)
    elif aqi_val > 200:
        st.markdown(f"""
        <div class='alert-banner alert-poor'>
            <span style='font-size:24px;'>⚠️</span>
            <div><b>POOR AIR QUALITY ADVISORY (AQI {aqi_val} - Poor):</b> Breathing discomfort to most people on prolonged exposure. Limit prolonged outdoor exertion.</div>
        </div>
        """, unsafe_allow_html=True)
    elif aqi_val > 100:
        st.markdown(f"""
        <div class='alert-banner alert-moderate'>
            <span style='font-size:24px;'>ℹ️</span>
            <div><b>MODERATE AIR QUALITY (AQI {aqi_val} - Moderate):</b> Breathing discomfort to people with asthma, lung, and heart diseases.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class='alert-banner alert-good'>
            <span style='font-size:24px;'>✅</span>
            <div><b>GOOD / SATISFACTORY AIR QUALITY (AQI {aqi_val} - {cat}):</b> Clean atmospheric air. Minimal or negligible health impacts.</div>
        </div>
        """, unsafe_allow_html=True)

    # 4 Horizon KPI Metric Cards
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Predicted AQI (Next Hour)</div>
            <div class='metric-value'>{active_station_rec['predicted_aqi']}</div>
            <div class='metric-delta'><span class='badge-cpcb badge-{cat.lower().replace(" ", "-")}'>{cat}</span> ({active_station_rec['prominent_pollutant']})</div>
        </div>
        """, unsafe_allow_html=True)
    with fc2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>PM2.5 Next-Hour Forecast</div>
            <div class='metric-value'>{active_station_rec['predicted_pm25_1h']:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#38bdf8;'>Sub-Index: {active_station_rec['pm25_sub_index']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
    with fc3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>PM10 Next-Hour Forecast</div>
            <div class='metric-value'>{active_station_rec['predicted_pm10_1h']:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#38bdf8;'>Sub-Index: {active_station_rec['pm10_sub_index']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
    with fc4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>PM2.5 6-Hour Extended</div>
            <div class='metric-value'>{active_station_rec['predicted_pm25_6h']:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#a855f7;'>Lead Horizon Projection</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    # 48-Hour Historical Trajectory + Multi-Horizon Forecast Plot
    ts_col, diag_col = st.columns([2.2, 1])
    
    with ts_col:
        st.markdown("#### 48-Hour Historical Trajectory & Forecast Horizon")
        ts_df = load_station_timeseries(active_station_id, limit_hours=48)
        
        last_time = pd.to_datetime(ts_df["timestamp_ist"].iloc[-1])
        t1_time = last_time + pd.Timedelta(hours=1)
        t6_time = last_time + pd.Timedelta(hours=6)
        
        # Monte Carlo Dropout predictive uncertainty (std ~ 9.3 ug/m3)
        mc_sigma = 9.31
        lower_t1 = max(0.0, active_station_rec['predicted_pm25_1h'] - 1.96 * mc_sigma)
        upper_t1 = active_station_rec['predicted_pm25_1h'] + 1.96 * mc_sigma
        lower_t6 = max(0.0, active_station_rec['predicted_pm25_6h'] - 2.5 * mc_sigma)
        upper_t6 = active_station_rec['predicted_pm25_6h'] + 2.5 * mc_sigma
        
        fig_ts = go.Figure()
        
        # Historical Ground Truth
        fig_ts.add_trace(go.Scatter(
            x=ts_df["timestamp_ist"],
            y=ts_df["pm25"],
            mode="lines+markers",
            name="Observed PM2.5 (Ground Truth)",
            line=dict(color="#38bdf8", width=2.5),
            marker=dict(size=4)
        ))
        
        # NAAQS 24h Threshold line
        fig_ts.add_hline(
            y=60,
            line_dash="dot",
            line_color="#22c55e",
            annotation_text="NAAQS 24h Standard (60 μg/m³)",
            annotation_position="bottom right"
        )
        
        # Forecast connecting dashed line
        fig_ts.add_trace(go.Scatter(
            x=[last_time, t1_time, t6_time],
            y=[ts_df["pm25"].iloc[-1], active_station_rec['predicted_pm25_1h'], active_station_rec['predicted_pm25_6h']],
            mode="lines",
            name="Forecast Trajectory",
            line=dict(color="#f97316", width=2, dash="dash")
        ))
        
        # T+1 Forecast Point
        fig_ts.add_trace(go.Scatter(
            x=[t1_time],
            y=[active_station_rec['predicted_pm25_1h']],
            mode="markers+text",
            name=f"T+1h Forecast ({active_station_rec['predicted_pm25_1h']:.1f} μg/m³)",
            marker=dict(color="#ef4444", size=11, symbol="diamond"),
            text=[f"{active_station_rec['predicted_pm25_1h']:.1f}"],
            textposition="top center"
        ))
        
        # T+6 Forecast Point
        fig_ts.add_trace(go.Scatter(
            x=[t6_time],
            y=[active_station_rec['predicted_pm25_6h']],
            mode="markers+text",
            name=f"T+6h Forecast ({active_station_rec['predicted_pm25_6h']:.1f} μg/m³)",
            marker=dict(color="#a855f7", size=11, symbol="star"),
            text=[f"{active_station_rec['predicted_pm25_6h']:.1f}"],
            textposition="top center"
        ))
        
        # Uncertainty band
        fig_ts.add_trace(go.Scatter(
            x=[t1_time, t6_time, t6_time, t1_time],
            y=[upper_t1, upper_t6, lower_t6, lower_t1],
            fill="toself",
            fillcolor="rgba(239, 68, 68, 0.15)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            showlegend=True,
            name="95% Predictive Uncertainty Band"
        ))
        
        fig_ts.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Timeline (IST)",
            yaxis_title="PM2.5 Concentration (μg/m³)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_ts, use_container_width=True)

    with diag_col:
        st.markdown("#### Atmospheric Dispersion Diagnostics")
        latest_stat_row = station_latest_df[station_latest_df["station_id"] == active_station_id].iloc[0]
        
        vi = latest_stat_row.get("ventilation_index", 1500)
        pbl = latest_stat_row.get("PBL_Height", 600)
        ws = latest_stat_row.get("Wind_Speed", 2.0)
        temp = latest_stat_row.get("Temperature", 25.0)
        rh = latest_stat_row.get("Relative_Humidity", 60.0)
        aod = latest_stat_row.get("AOD", np.nan)
        
        st.markdown(f"**Ventilation Index ($V$):** `{vi:.0f} m²/s`")
        if vi < 1000:
            st.error("🚨 Severe Atmospheric Stagnation: Air mass trapped. Zero dispersion.")
        elif vi < 2500:
            st.warning("⚠️ Moderate Dispersion Capacity.")
        else:
            st.success("✅ Favorable Dispersion: Active vertical mixing and ventilation.")
            
        st.markdown(f"""
        - **Boundary Layer Height (PBL):** `{pbl:.0f} m`
        - **Surface Wind Speed:** `{ws:.1f} m/s`
        - **Surface Temperature:** `{temp:.1f} °C`
        - **Relative Humidity:** `{rh:.1f} %`
        - **Satellite AOD:** `{aod:.3f}` {"" if not np.isnan(aod) else "(Cloud Masked / Unavailable)"}
        """)
        
        st.markdown("""
        <div class='sci-disclosure'>
            <b>Uncertainty Metric:</b><br/>
            Shaded confidence envelope reflects the 95% predictive interval estimated via Monte Carlo Dropout deep learning (Phase 7).
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# SECTION D: ALL-INDIA MONITORING STATION NETWORK
# ==============================================================================

elif selected_section == "📍 Monitoring Station Network":
    st.title("📍 All-India Benchmark Monitoring Station Network")
    st.markdown(
        "Network of **13 benchmark Continuous Ambient Air Quality Monitoring Stations (CAAQMS)** "
        "operated under the National Air Quality Monitoring Programme across 8 states and union territories."
    )
    
    # PyDeck Station Map
    st_layer = pdk.Layer(
        "ScatterplotLayer",
        data=network_summary_df,
        get_position=["longitude", "latitude"],
        get_fill_color="color_rgba",
        get_line_color=[255, 255, 255, 255],
        get_line_width=3,
        stroked=True,
        get_radius=35000,
        pickable=True,
        auto_highlight=True
    )
    
    st_deck = pdk.Deck(
        layers=[st_layer],
        initial_view_state=pdk.ViewState(latitude=22.5, longitude=79.5, zoom=4.3),
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={
            "html": """
            <div style="font-family: sans-serif; padding: 8px; font-size: 13px;">
                <b style="color:#38bdf8;">{city} – {station_name}</b><br/>
                <b>State:</b> {state}<br/>
                <b>Observed PM2.5:</b> {observed_pm25} μg/m³<br/>
                <b>Predicted AQI:</b> <span style="font-weight:bold;">{predicted_aqi}</span> ({aqi_category})<br/>
                <b>Alert Level:</b> {alert_level}
            </div>
            """,
            "style": {"backgroundColor": "#0f172a", "color": "#f8fafc", "border": "1px solid #38bdf8"}
        }
    )
    st.pydeck_chart(st_deck, height=450)
    
    st.markdown("---")
    
    # Search and Filter Network Controls
    s_c1, s_c2 = st.columns([1.5, 2.5])
    with s_c1:
        sort_by = st.selectbox(
            "Sort Stations By:",
            ["Highest Predicted AQI", "Lowest Predicted AQI", "Highest PM2.5", "City Name"]
        )
    with s_c2:
        search_kw = st.text_input("Search Station or City:", placeholder="e.g. Delhi, Peenya, Varanasi")
        
    filtered_net = network_summary_df.copy()
    if search_kw:
        filtered_net = filtered_net[
            filtered_net["city"].str.contains(search_kw, case=False, na=False) |
            filtered_net["station_name"].str.contains(search_kw, case=False, na=False) |
            filtered_net["state"].str.contains(search_kw, case=False, na=False)
        ]
        
    if sort_by == "Highest Predicted AQI":
        filtered_net = filtered_net.sort_values("predicted_aqi", ascending=False)
    elif sort_by == "Lowest Predicted AQI":
        filtered_net = filtered_net.sort_values("predicted_aqi", ascending=True)
    elif sort_by == "Highest PM2.5":
        filtered_net = filtered_net.sort_values("observed_pm25", ascending=False)
    else:
        filtered_net = filtered_net.sort_values("city", ascending=True)

    # Station Network Ranking Bar Chart
    st.markdown("#### Network Station AQI Ranking & Health Advisory")
    fig_st_bar = px.bar(
        filtered_net,
        x="predicted_aqi",
        y="city",
        orientation="h",
        color="aqi_category",
        color_discrete_map=CPCB_HEX_MAP,
        text="predicted_aqi",
        hover_data=["station_name", "state", "observed_pm25", "predicted_pm25_1h", "alert_level"]
    )
    fig_st_bar.add_vline(x=100, line_dash="dash", line_color="#50b848", annotation_text="NAAQS Satisfactory Threshold (100)")
    fig_st_bar.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title="Predicted AQI",
        yaxis_title="City",
        yaxis={'categoryorder':'total ascending'}
    )
    fig_st_bar.update_traces(textposition='outside')
    st.plotly_chart(fig_st_bar, use_container_width=True)
    
    # Station Summary Table
    st.markdown("#### Complete CAAQMS Monitoring Station Registry")
    display_cols = [
        "city", "station_name", "state", "observed_pm25", "predicted_pm25_1h",
        "predicted_pm10_1h", "predicted_aqi", "aqi_category", "alert_level"
    ]
    st.dataframe(
        filtered_net[display_cols].rename(columns={
            "city": "City",
            "station_name": "Station",
            "state": "State",
            "observed_pm25": "Obs PM2.5",
            "predicted_pm25_1h": "Pred PM2.5 (1h)",
            "predicted_pm10_1h": "Pred PM10 (1h)",
            "predicted_aqi": "AQI",
            "aqi_category": "Category",
            "alert_level": "Alert"
        }),
        width="stretch"
    )

# ==============================================================================
# SECTION E: WHAT-IF ATMOSPHERIC SIMULATOR
# ==============================================================================

elif selected_section == "🧪 What-If Atmospheric Simulator":
    st.title("🧪 What-If Atmospheric Stagnation & Sensitivity Simulator")
    st.markdown(
        "Evaluate how atmospheric stagnation, nocturnal thermal inversion, wind decoupling, and prior emissions "
        "interact to drive next-hour air quality. All simulations use the production Scikit-Learn `AQIPredictor` pipeline."
    )
    
    # Get active station default values
    base_stat = station_latest_df[station_latest_df["station_id"] == active_station_id].iloc[0]
    
    st.markdown(f"**Baseline Station Anchor:** `{base_stat['station_name']}`, `{base_stat['city']}`")
    
    sim_col1, sim_col2, sim_col3 = st.columns(3)
    with sim_col1:
        st.markdown("##### 1. Particulate History & Thermal State")
        s_lag1 = st.slider(
            "Current Ground PM2.5 (Lag 1h, μg/m³):",
            min_value=10.0, max_value=450.0,
            value=float(base_stat["lag_1h"]) if not np.isnan(base_stat["lag_1h"]) else 85.0,
            step=5.0
        )
        s_temp = st.slider(
            "Surface Temperature (°C):",
            min_value=4.0, max_value=46.0,
            value=float(base_stat["Temperature"]) if not np.isnan(base_stat["Temperature"]) else 24.0,
            step=0.5
        )
    with sim_col2:
        st.markdown("##### 2. Atmospheric Dynamics & Mixing")
        s_ws = st.slider(
            "Surface Wind Speed (m/s):",
            min_value=0.2, max_value=12.0,
            value=float(base_stat["Wind_Speed"]) if not np.isnan(base_stat["Wind_Speed"]) else 1.8,
            step=0.1
        )
        s_pbl = st.slider(
            "Boundary Layer Height (PBL, m):",
            min_value=100.0, max_value=3000.0,
            value=float(base_stat["PBL_Height"]) if not np.isnan(base_stat["PBL_Height"]) else 550.0,
            step=50.0
        )
    with sim_col3:
        st.markdown("##### 3. Moisture & Columnar Aerosols")
        s_rh = st.slider(
            "Relative Humidity (%):",
            min_value=15.0, max_value=98.0,
            value=float(base_stat["Relative_Humidity"]) if not np.isnan(base_stat["Relative_Humidity"]) else 65.0,
            step=1.0
        )
        s_aod = st.slider(
            "Satellite Columnar AOD:",
            min_value=0.1, max_value=1.5,
            value=0.65,
            step=0.05
        )
        
    # Compute simulated ventilation index
    sim_vi = s_ws * s_pbl
    
    # Construct feature payload for predictor
    sim_payload = base_stat.to_dict()
    sim_payload["lag_1h"] = s_lag1
    sim_payload["lag_2h"] = s_lag1 * 0.95
    sim_payload["lag_3h"] = s_lag1 * 0.92
    sim_payload["rolling_mean_3h"] = s_lag1 * 0.98
    sim_payload["Temperature"] = s_temp
    sim_payload["Wind_Speed"] = s_ws
    sim_payload["PBL_Height"] = s_pbl
    sim_payload["ventilation_index"] = sim_vi
    sim_payload["Relative_Humidity"] = s_rh
    sim_payload["AOD"] = s_aod
    
    # Run prediction through real pipeline
    sim_out = predictor.predict(sim_payload)
    
    st.markdown("---")
    st.markdown("#### 🎯 Simulation Outcome vs Baseline")
    
    # Delta calculations
    base_pm25 = active_station_rec["predicted_pm25_1h"]
    base_aqi = active_station_rec["predicted_aqi"]
    d_pm25 = sim_out["predicted_pm25_1h"] - base_pm25
    d_aqi = sim_out["predicted_aqi"] - base_aqi
    
    res1, res2, res3, res4 = st.columns(4)
    with res1:
        vi_class = "🚨 Stagnation" if sim_vi < 1000 else ("⚠️ Moderate" if sim_vi < 2500 else "✅ Dispersive")
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Simulated Ventilation Index</div>
            <div class='metric-value'>{sim_vi:.0f} <span style='font-size:14px; color:#94a3b8;'>m²/s</span></div>
            <div class='metric-delta'>{vi_class}</div>
        </div>
        """, unsafe_allow_html=True)
    with res2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Simulated Next-Hour PM2.5</div>
            <div class='metric-value'>{sim_out['predicted_pm25_1h']:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:{"#ef4444" if d_pm25 > 0 else "#22c55e"};'>{d_pm25:+.1f} μg/m³ vs Baseline</div>
        </div>
        """, unsafe_allow_html=True)
    with res3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Simulated Predicted AQI</div>
            <div class='metric-value'>{sim_out['predicted_aqi']}</div>
            <div class='metric-delta'><span class='badge-cpcb badge-{sim_out['aqi_category'].lower().replace(" ", "-")}'>{sim_out['aqi_category']}</span> ({d_aqi:+d} AQI)</div>
        </div>
        """, unsafe_allow_html=True)
    with res4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Simulated 6h Ahead PM2.5</div>
            <div class='metric-value'>{sim_out['predicted_pm25_6h']:.1f} <span style='font-size:14px; color:#94a3b8;'>μg/m³</span></div>
            <div class='metric-delta' style='color:#a855f7;'>Lead Forecast</div>
        </div>
        """, unsafe_allow_html=True)

    # Comparison Visualizer
    st.markdown("---")
    sim_chart_col, sim_txt_col = st.columns([1.5, 1])
    
    with sim_chart_col:
        st.markdown("##### Baseline vs Simulated Metric Comparison")
        comp_df = pd.DataFrame({
            "Metric": ["Next-Hour PM2.5 (μg/m³)", "Next-Hour PM10 (μg/m³)", "Predicted AQI", "6-Hour PM2.5 (μg/m³)"],
            "Baseline": [base_pm25, active_station_rec["predicted_pm10_1h"], base_aqi, active_station_rec["predicted_pm25_6h"]],
            "Simulated": [sim_out["predicted_pm25_1h"], sim_out["predicted_pm10_1h"], sim_out["predicted_aqi"], sim_out["predicted_pm25_6h"]]
        })
        
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(x=comp_df["Metric"], y=comp_df["Baseline"], name="Baseline Condition", marker_color="#38bdf8"))
        fig_comp.add_trace(go.Bar(x=comp_df["Metric"], y=comp_df["Simulated"], name="Simulated Scenario", marker_color="#f97316"))
        fig_comp.update_layout(
            barmode="group",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_comp, use_container_width=True)

    with sim_txt_col:
        st.markdown("##### 🔬 Atmospheric Physics Mechanics")
        st.markdown(r"""
        - **Ventilation Index Threshold ($V < 1000\text{ m}^2/s$):** When wind speed drops below 1.5 m/s and boundary layer height compresses below 500 m, turbulent kinetic energy is insufficient to lift surface particulates, resulting in rapid particulate accumulation.
        - **Thermal Decoupling:** In nocturnal winter conditions, radiative cooling produces an inverted thermal lapse rate ($dT/dz > 0$), acting as a lid that traps ground emissions.
        - **Hygroscopic Aerosol Growth:** At high relative humidity ($RH > 75\%$), water vapor condenses onto inorganic aerosol salts (sulfates, nitrates), triggering aerosol swelling and scattering cross-section inflation.
        """)

# ==============================================================================
# SECTION F: SPATIAL UNCERTAINTY EXPLORER
# ==============================================================================

elif selected_section == "🌐 Spatial Uncertainty Explorer":
    st.title("🌐 India-Wide Spatial Uncertainty Explorer")
    st.markdown(
        "Geospatial visualization of multi-model ensemble predictive standard deviation "
        "($\\sigma_{\\text{spatial}}$ in $\\mu\\text{g/m}^3$) across **26,001 grid cells** covering India. "
        "Derived from ensemble variance across HistGradientBoosting, Random Forest, and XGBoost architectures."
    )
    
    unc_c1, unc_c2 = st.columns([1.5, 2.5])
    with unc_c1:
        unc_season = st.selectbox(
            "Select Season:",
            ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"],
            index=0,
            key="unc_season_select"
        )
    with unc_c2:
        st.markdown("""
        <div style='margin-top:12px; font-size:13px; color:#cbd5e1;'>
            <b>Multi-Model Ensemble Spread:</b> $\\sigma_{\\text{spatial}} = \\sqrt{\\frac{1}{M}\\sum_{m=1}^M (\\hat{y}_m - \\bar{y})^2}$
        </div>
        """, unsafe_allow_html=True)
        
    unc_df = load_spatial_grid_predictions(unc_season)
    
    # Uncertainty Legend
    st.markdown("""
    <div class='legend-container'>
        <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>Predictive Uncertainty (σ, μg/m³):</span>
        <div class='legend-item'><div class='legend-color' style='background:#14b8a6;'></div> Very Low (&lt; 3)</div>
        <div class='legend-item'><div class='legend-color' style='background:#22c55e;'></div> Low (3 – 5)</div>
        <div class='legend-item'><div class='legend-color' style='background:#eab308;'></div> Moderate (5 – 8)</div>
        <div class='legend-item'><div class='legend-color' style='background:#f97316;'></div> Elevated (8 – 12)</div>
        <div class='legend-item'><div class='legend-color' style='background:#e11d48;'></div> High (&gt; 12)</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Uncertainty Deck.gl Layer
    unc_layer = pdk.Layer(
        "ScatterplotLayer",
        data=unc_df,
        get_position=["longitude", "latitude"],
        get_fill_color="unc_color_rgba",
        get_radius=7500,
        pickable=True,
        opacity=0.78,
        stroked=False,
        auto_highlight=True
    )
    
    unc_deck = pdk.Deck(
        layers=[unc_layer],
        initial_view_state=pdk.ViewState(latitude=22.8, longitude=79.6, zoom=4.2),
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={
            "html": """
            <div style="font-family: sans-serif; padding: 10px; font-size: 13px;">
                <b style="color: #38bdf8;">Grid Cell ({latitude}°N, {longitude}°E)</b><br/>
                <hr style="border:0.5px solid #334155; margin:4px 0;"/>
                <b>Season:</b> {season}<br/>
                <b>Spatial Mean PM2.5:</b> {predicted_pm25} μg/m³<br/>
                <b>Ensemble Std Dev (σ):</b> <span style="font-weight:bold; color:#f43f5e;">±{spatial_std_pm25} μg/m³</span><br/>
                <b>Ensemble Variance (σ²):</b> {spatial_variance_pm25}<br/>
                <b>Ventilation Index:</b> {ventilation_index} m²/s
            </div>
            """,
            "style": {"backgroundColor": "#0f172a", "color": "#f8fafc", "border": "1px solid #f43f5e"}
        }
    )
    st.pydeck_chart(unc_deck, height=650)
    
    # Regional Callouts & Scientific Disclosure
    st.markdown("---")
    uc_col1, uc_col2 = st.columns(2)
    with uc_col1:
        st.markdown("""
        <div class='metric-card'>
            <div style='color:#f43f5e; font-weight:700; font-size:14px; margin-bottom:6px;'>⛰️ High Uncertainty Regions</div>
            <p style='color:#cbd5e1; font-size:13px; line-height:1.5; margin:0;'>
                <b>Himalayan Foot-Hills & Complex Terrain:</b> Mountain topography induces acute microclimatic gradients and satellite AOD cloud masking. Models exhibit structural disagreement where elevation transitions rapidly.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with uc_col2:
        st.markdown("""
        <div class='metric-card'>
            <div style='color:#22c55e; font-weight:700; font-size:14px; margin-bottom:6px;'>🌾 Low Uncertainty Regions</div>
            <p style='color:#cbd5e1; font-size:13px; line-height:1.5; margin:0;'>
                <b>Indo-Gangetic Basin & Deccan Plateau:</b> Spatially contiguous terrain and homogeneous meteorological reanalysis profiles lead to tight ensemble consensus among gradient boosted trees and random forests.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("""
    <div class='sci-disclosure'>
        <b>CRITICAL SCIENTIFIC INTEGRITY DISCLOSURE:</b><br/>
        This uncertainty surface illustrates <b>multi-model ensemble disagreement</b> (epistemic model divergence between HistGradientBoosting, Random Forest, and XGBoost). It is <b>not</b> an automatically calibrated Bayesian credible interval or a guaranteed margin of error. It highlights geographic zones where environmental reanalysis and satellite proxies diverge most significantly.
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# SECTION G: MODEL PERFORMANCE & EXPLAINABILITY
# ==============================================================================

elif selected_section == "📊 Model Benchmarks & Explainability":
    st.title("📊 Model Benchmarks, Validation & Explainability")
    st.markdown(
        "Academic comparative benchmarking across multiple machine learning and deep learning models "
        "trained on **204,843 station-hours** of authentic CPCB ground-truth observations."
    )
    
    # Load Model Metrics
    metrics_list = load_model_benchmark_metrics()
    metrics_df = pd.DataFrame(metrics_list)
    
    # Model Comparison Chart (Plotly)
    st.markdown("#### 1. Multi-Model Benchmark Comparison (Holdout Test Set)")
    
    fig_bench = go.Figure()
    fig_bench.add_trace(go.Bar(
        x=metrics_df["Model"],
        y=metrics_df["MAE"],
        name="Mean Absolute Error (MAE)",
        marker_color="#38bdf8",
        text=metrics_df["MAE"],
        textposition="outside"
    ))
    fig_bench.add_trace(go.Bar(
        x=metrics_df["Model"],
        y=metrics_df["RMSE"],
        name="Root Mean Squared Error (RMSE)",
        marker_color="#f97316",
        text=metrics_df["RMSE"],
        textposition="outside"
    ))
    fig_bench.add_trace(go.Bar(
        x=metrics_df["Model"],
        y=metrics_df["R2"] * 30,  # Scaled for secondary visual comparison
        name="R² Score (×30)",
        marker_color="#22c55e",
        text=[f"{r:.4f}" for r in metrics_df["R2"]],
        textposition="outside"
    ))
    fig_bench.update_layout(
        barmode="group",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis_title="Model Architecture",
        yaxis_title="Metric Value",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_bench, use_container_width=True)
    
    # Benchmark Metrics Table
    st.dataframe(
        metrics_df[["Model", "MAE", "RMSE", "R2", "MAPE", "Pearson_r", "Training_Time_s"]].rename(columns={
            "MAE": "MAE (μg/m³)",
            "RMSE": "RMSE (μg/m³)",
            "R2": "R² Score",
            "MAPE": "MAPE (%)",
            "Pearson_r": "Pearson r",
            "Training_Time_s": "Train Time (s)"
        }),
        width="stretch"
    )

    st.markdown("---")
    
    # Actual vs Predicted & Residuals (from 3,000 holdout test predictions)
    test_pred_df = load_test_predictions_sample(3000)
    
    sc_c1, sc_c2 = st.columns(2)
    with sc_c1:
        st.markdown("#### 2. Actual vs. Predicted PM2.5 (Holdout Test Set)")
        fig_scatter = go.Figure()
        fig_scatter.add_trace(go.Scatter(
            x=test_pred_df["actual_pm25"],
            y=test_pred_df["predictive_mean"],
            mode="markers",
            marker=dict(color="#38bdf8", size=4, opacity=0.45),
            name="Test Predictions"
        ))
        # 1:1 Identity Line
        max_val = max(test_pred_df["actual_pm25"].max(), test_pred_df["predictive_mean"].max())
        fig_scatter.add_trace(go.Scatter(
            x=[0, max_val],
            y=[0, max_val],
            mode="lines",
            line=dict(color="#ef4444", width=2, dash="dash"),
            name="Ideal Identity (y = x)"
        ))
        fig_scatter.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20),
            xaxis_title="Observed Ground Truth PM2.5 (μg/m³)",
            yaxis_title="Predicted PM2.5 (μg/m³)"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    with sc_c2:
        st.markdown("#### 3. Residual Error Distribution (y − ŷ)")
        fig_resid = px.histogram(
            test_pred_df,
            x="residual",
            nbins=50,
            color_discrete_sequence=["#a855f7"]
        )
        fig_resid.add_vline(x=0, line_dash="solid", line_color="#f8fafc", annotation_text="Zero Bias")
        fig_resid.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20),
            xaxis_title="Residual Error: Observed − Predicted (μg/m³)",
            yaxis_title="Frequency"
        )
        st.plotly_chart(fig_resid, use_container_width=True)

    st.markdown("---")
    
    # Feature Importance Analysis
    st.markdown("#### 4. Feature Importance Hierarchy (Random Forest Regressor)")
    fi_df = load_feature_importances()
    if not fi_df.empty:
        fig_fi = px.bar(
            fi_df,
            x="Importance",
            y="Feature",
            orientation="h",
            color="Importance",
            color_continuous_scale="Blues"
        )
        fig_fi.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20),
            yaxis={'categoryorder':'total ascending'},
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_fi, use_container_width=True)
        
    st.markdown("""
    <div class='sci-disclosure'>
        <b>Validation vs. Test Protocol:</b><br/>
        All models were trained on 2024 hourly records and validated using walk-forward temporal splits. The final benchmark evaluation was conducted on a strictly chronological holdout test set (late 2025 – 2026) to prevent any future temporal data leakage.
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# SECTION H: HCHO HOTSPOT INTELLIGENCE – INDIA
# ==============================================================================

elif selected_section == "🛰️ HCHO Hotspot Intelligence":
    st.title("🛰️ HCHO Hotspot Intelligence – India")
    st.markdown(
        "Independent satellite remote sensing module monitoring **Tropospheric Formaldehyde (HCHO) Column Density** "
        "from **Sentinel-5P / TROPOMI (3.5 × 5.5 km resolution)**. Integrates statistical Z-score anomaly detection, "
        "geospatial DBSCAN clustering, Fire Radiative Power (FRP) lag cross-correlation, and 48-hour backward kinematic trajectories."
    )
    
    # Controls Toolbar
    hc_col1, hc_col2, hc_col3, hc_col4 = st.columns([1.5, 2.5, 1.5, 1.5])
    with hc_col1:
        sel_hcho_season = st.selectbox(
            "Synoptic Season:",
            ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"],
            index=3,  # Post-monsoon default for stubble fires
            key="hcho_season_select"
        )
    with hc_col2:
        map_mode = st.selectbox(
            "Visualization Layer Mode:",
            [
                "1. HCHO Tropospheric Column Density (μmol/m²)",
                "2. Z-Score Anomaly Surface (Z ≥ 2.0)",
                "3. DBSCAN Hotspot Clusters (eps=65km, MinPts=6)",
                "4. Fire Radiative Power (FRP) Thermal Overlay",
                "5. 48-Hour Backward Kinematic Trajectories"
            ],
            index=0
        )
    with hc_col3:
        anom_thresh = st.slider("Anomaly Gate (Z ≥):", min_value=1.5, max_value=3.5, value=2.0, step=0.25)
    with hc_col4:
        hcho_pt_radius = st.slider("Grid Radius (m):", min_value=4000, max_value=12000, value=7500, step=500, key="hcho_rad_slider")

    # Load datasets
    grid_data = load_hcho_grid_data(sel_hcho_season)
    clusters_data = load_hcho_clusters_data(sel_hcho_season)
    lag_data = load_hcho_lag_data()
    traj_data = load_hcho_trajectories()

    # National KPI Metrics
    valid_mask = grid_data["hcho_available"] == 1
    valid_hcho = grid_data.loc[valid_mask, "hcho_umol_m2"]
    mean_hcho_nat = valid_hcho.mean() if not valid_hcho.empty else 0.0
    peak_hcho_nat = valid_hcho.max() if not valid_hcho.empty else 0.0
    total_anomalies = ((grid_data["z_score"] >= anom_thresh) & valid_mask).sum()
    n_clusters = len(clusters_data)
    qa_valid_rate = (valid_mask.sum() / len(grid_data)) * 100 if len(grid_data) > 0 else 0.0

    hk1, hk2, hk3, hk4, hk5 = st.columns(5)
    with hk1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>National Mean HCHO</div>
            <div class='metric-value'>{mean_hcho_nat:.1f} <span style='font-size:14px; color:#94a3b8;'>μmol/m²</span></div>
            <div class='metric-delta' style='color:#38bdf8;'>{(mean_hcho_nat * 0.06022):.2f} × 10¹⁵ molec/cm²</div>
        </div>
        """, unsafe_allow_html=True)
    with hk2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Peak Column Hotspot</div>
            <div class='metric-value'>{peak_hcho_nat:.1f} <span style='font-size:14px; color:#94a3b8;'>μmol/m²</span></div>
            <div class='metric-delta' style='color:#ef4444;'>Acute Plume Influx</div>
        </div>
        """, unsafe_allow_html=True)
    with hk3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Positive Anomalies</div>
            <div class='metric-value'>{total_anomalies:,}</div>
            <div class='metric-delta' style='color:#f97316;'>Z ≥ {anom_thresh:.2f} Departures</div>
        </div>
        """, unsafe_allow_html=True)
    with hk4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Active Hotspot Clusters</div>
            <div class='metric-value'>{n_clusters}</div>
            <div class='metric-delta' style='color:#a855f7;'>DBSCAN (eps=65km)</div>
        </div>
        """, unsafe_allow_html=True)
    with hk5:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>TROPOMI Valid Pixel Rate</div>
            <div class='metric-value'>{qa_valid_rate:.1f}%</div>
            <div class='metric-delta' style='color:#22c55e;'>QA ≥ 0.5 Quality Gate</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Map Legend Bar depending on mode
    if "1." in map_mode:
        st.markdown("""
        <div class='legend-container'>
            <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>HCHO Tropospheric Column Density (μmol/m²):</span>
            <div class='legend-item'><div class='legend-color' style='background:#38bdf8;'></div> Low (&lt; 50)</div>
            <div class='legend-item'><div class='legend-color' style='background:#22c55e;'></div> Moderate (50 – 90)</div>
            <div class='legend-item'><div class='legend-color' style='background:#f59e0b;'></div> Elevated (90 – 130)</div>
            <div class='legend-item'><div class='legend-color' style='background:#f97316;'></div> High (130 – 180)</div>
            <div class='legend-item'><div class='legend-color' style='background:#e11d48;'></div> Extreme Hotspot (&gt; 180)</div>
        </div>
        """, unsafe_allow_html=True)
    elif "2." in map_mode:
        st.markdown(f"""
        <div class='legend-container'>
            <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>Z-Score Anomaly Surface (Baseline departure):</span>
            <div class='legend-item'><div class='legend-color' style='background:#334155;'></div> Normal Baseline (Z &lt; 1.5)</div>
            <div class='legend-item'><div class='legend-color' style='background:#eab308;'></div> Elevated (1.5 ≤ Z &lt; 2.0)</div>
            <div class='legend-item'><div class='legend-color' style='background:#f97316;'></div> Positive Anomaly (2.0 ≤ Z &lt; 2.5)</div>
            <div class='legend-item'><div class='legend-color' style='background:#ef4444;'></div> Strong Anomaly (2.5 ≤ Z &lt; 3.0)</div>
            <div class='legend-item'><div class='legend-color' style='background:#a855f7;'></div> Extreme Hotspot (Z ≥ 3.0)</div>
        </div>
        """, unsafe_allow_html=True)
    elif "3." in map_mode:
        st.markdown("""
        <div class='legend-container'>
            <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>DBSCAN Hotspot Clusters (Haversine 65km):</span>
            <div class='legend-item'><div class='legend-color' style='background:#475569;'></div> Spatial Noise (Unclustered)</div>
            <div class='legend-item'><div class='legend-color' style='background:#ef4444;'></div> Cluster 0</div>
            <div class='legend-item'><div class='legend-color' style='background:#3b82f6;'></div> Cluster 1</div>
            <div class='legend-item'><div class='legend-color' style='background:#10b981;'></div> Cluster 2</div>
            <div class='legend-item'><div class='legend-color' style='background:#f59e0b;'></div> Cluster 3</div>
            <div class='legend-item'><div class='legend-color' style='background:#a855f7;'></div> Cluster 4+</div>
            <div class='legend-item' style='margin-left:14px;'><div class='legend-color' style='background:#ffffff; border:2px solid #00e5ff;'></div> Cluster Centroid</div>
        </div>
        """, unsafe_allow_html=True)
    elif "4." in map_mode:
        st.markdown("""
        <div class='legend-container'>
            <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>Thermal Radiative Energy:</span>
            <div class='legend-item'><div class='legend-color' style='background:#ef4444;'></div> Active Fire Hotspot (FRP &gt; 15 MW)</div>
            <div class='legend-item'><div class='legend-color' style='background:#334155;'></div> Non-Fire Background</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class='legend-container'>
            <span style='font-size:12px; font-weight:700; color:#f8fafc; margin-right:8px;'>Kinematic Atmospheric Advection:</span>
            <div class='legend-item'><div class='legend-color' style='background:#f97316; height:3px;'></div> 48-Hour Backward Upwind Trajectory</div>
            <div class='legend-item'><div class='legend-color' style='background:#ffffff; border:1px solid #38bdf8;'></div> Receptor Hotspot Centroid</div>
        </div>
        """, unsafe_allow_html=True)

    # Build PyDeck layers
    hcho_map_df = grid_data.copy()
    if "1." in map_mode:
        hcho_map_df["color_rgba"] = hcho_map_df["hcho_umol_m2"].apply(get_hcho_conc_rgba)
    elif "2." in map_mode:
        hcho_map_df["color_rgba"] = hcho_map_df["z_score"].apply(get_hcho_anomaly_rgba)
    elif "3." in map_mode:
        hcho_map_df["color_rgba"] = hcho_map_df["cluster_id"].apply(get_cluster_rgba)
    elif "4." in map_mode:
        # Fire overlay
        hcho_map_df["color_rgba"] = [
            [239, 68, 68, 220] if f > 15.0 else [51, 65, 85, 80]
            for f in hcho_map_df["FRP_MW"]
        ]
    else:
        hcho_map_df["color_rgba"] = hcho_map_df["z_score"].apply(get_hcho_anomaly_rgba)

    hcho_layers = []

    # Primary Gridded Layer
    hcho_grid_layer = pdk.Layer(
        "ScatterplotLayer",
        data=hcho_map_df,
        get_position=["longitude", "latitude"],
        get_fill_color="color_rgba",
        get_radius=hcho_pt_radius,
        pickable=True,
        opacity=0.8,
        stroked=False,
        auto_highlight=True
    )
    hcho_layers.append(hcho_grid_layer)

    # Additional layers for Mode 3 (Centroids) and Mode 5 (Trajectories)
    if "3." in map_mode and not clusters_data.empty:
        centroid_df = clusters_data.copy()
        centroid_df["centroid_color"] = [[255, 255, 255, 255]] * len(centroid_df)
        centroid_layer = pdk.Layer(
            "ScatterplotLayer",
            data=centroid_df,
            get_position=["centroid_longitude", "centroid_latitude"],
            get_fill_color="centroid_color",
            get_line_color=[0, 229, 255, 255],
            get_line_width=3,
            stroked=True,
            get_radius=32000,
            pickable=True,
            auto_highlight=True
        )
        hcho_layers.append(centroid_layer)

    if "5." in map_mode and not traj_data.empty:
        # Group trajectory paths
        path_records = []
        for hname, grp in traj_data.groupby("hotspot_name"):
            coords = grp[["longitude", "latitude"]].values.tolist()
            path_records.append({
                "hotspot_name": hname,
                "path": coords,
                "color": [249, 115, 22, 240]
            })
        path_df = pd.DataFrame(path_records)
        traj_layer = pdk.Layer(
            "PathLayer",
            data=path_df,
            get_path="path",
            get_color="color",
            width_min_pixels=4,
            pickable=True
        )
        hcho_layers.append(traj_layer)

    hcho_view = pdk.ViewState(
        latitude=22.8,
        longitude=79.6,
        zoom=4.2,
        pitch=0,
        bearing=0
    )

    hcho_tooltip = """
    <div style="font-family: sans-serif; padding: 10px; font-size: 13px; line-height: 1.5;">
        <div style="font-size: 14px; font-weight: bold; color: #38bdf8; margin-bottom: 4px;">
            HCHO Grid Observation ({latitude}°N, {longitude}°E)
        </div>
        <hr style="border: 0.5px solid #334155; margin: 6px 0;" />
        <div><b>Season:</b> {season} ({season_code})</div>
        <div><b>HCHO Column:</b> <span style="font-weight:bold; color:#f8fafc;">{hcho_umol_m2} μmol/m²</span> ({hcho_1e15_molec_cm2} × 10¹⁵ molec/cm²)</div>
        <div><b>Standardized Anomaly (Z):</b> <span style="font-weight:bold; color:#f97316;">{z_score}</span></div>
        <div><b>DBSCAN Cluster ID:</b> {cluster_id}</div>
        <div><b>Fire Radiative Power:</b> {FRP_MW} MW</div>
        <div><b>Quality Assurance (QA):</b> {qa_value}</div>
        <div><b>Potential Source:</b> {potential_source_category}</div>
    </div>
    """

    hcho_deck = pdk.Deck(
        layers=hcho_layers,
        initial_view_state=hcho_view,
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={
            "html": hcho_tooltip,
            "style": {"backgroundColor": "#0f172a", "color": "#f8fafc", "border": "1px solid #38bdf8", "borderRadius": "8px"}
        }
    )

    st.pydeck_chart(hcho_deck, height=650)

    st.markdown("---")

    # Analytical Deep-Dive Tabs
    h_tab1, h_tab2, h_tab3, h_tab4 = st.tabs([
        "📊 Hotspot Cluster Registry & Ranking",
        "📈 FRP–HCHO Lag Cross-Correlation",
        "🌿 Seasonal Biogenic vs. Pyrogenic Trends",
        "🔬 Atmospheric Precursor Chemistry"
    ])

    with h_tab1:
        st.markdown("#### DBSCAN Hotspot Cluster Registry (Ranked by Anomaly)")
        if not clusters_data.empty:
            disp_c = clusters_data[[
                "cluster_id", "centroid_latitude", "centroid_longitude", "pixel_count",
                "mean_hcho_umol_m2", "peak_hcho_umol_m2", "mean_z_score", "rank_score", "potential_source_category"
            ]].rename(columns={
                "cluster_id": "Cluster ID",
                "centroid_latitude": "Centroid Lat (°N)",
                "centroid_longitude": "Centroid Lon (°E)",
                "pixel_count": "Grid Pixels",
                "mean_hcho_umol_m2": "Mean HCHO (μmol/m²)",
                "peak_hcho_umol_m2": "Peak HCHO (μmol/m²)",
                "mean_z_score": "Mean Z-Score",
                "rank_score": "Rank Score",
                "potential_source_category": "Potential Source Classification"
            })
            st.dataframe(disp_c, width="stretch")
        else:
            st.info("No DBSCAN clusters detected for this seasonal threshold.")

    with h_tab2:
        st.markdown("#### Fire Radiative Power (FRP) vs. HCHO Lag Cross-Correlation")
        st.markdown(
            "Evaluates whether pyrogenic biomass burning precedes elevated HCHO columns "
            "through secondary VOC photochemical oxidation (tau = 0 to 7 days)."
        )
        
        fig_lag = px.line(
            lag_data,
            x="lag_days",
            y="pearson_r",
            color="region",
            markers=True,
            labels={
                "lag_days": "Temporal Lag τ (Days after Fire Detection)",
                "pearson_r": "Pearson Cross-Correlation Coefficient r(τ)",
                "region": "Monitoring Airshed"
            },
            title="FRP–HCHO Lag Correlation Response Curve"
        )
        fig_lag.add_hline(y=0, line_dash="solid", line_color="#94a3b8", opacity=0.5)
        fig_lag.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_lag, use_container_width=True)
        
        st.markdown(r"""
        **Atmospheric Photochemical Kinetics:**
        - **Agricultural Fire Plumes (Punjab-Haryana):** Cross-correlation surges from $r = 0.86$ at $\tau = 0$ to a sharp peak of **$r = 0.98$ at $\tau = 1$ day** ($p < 10^{-40}$), before declining to $r = 0.28$ by $\tau = 5$ days. This confirms the physical delay between primary volatile organic emissions from stubble burning and downwind hydroxyl-radical oxidation into formaldehyde.
        - **Biogenic Control (Western Ghats):** Cross-correlation remains low and statistically insignificant ($r < 0.15, p > 0.35$), confirming that elevated biogenic HCHO is driven by solar temperature-dependent isoprene emissions rather than thermal combustion.
        """)

    with h_tab3:
        st.markdown("#### National Seasonal HCHO Distribution & Anomaly Frequency")
        # Group seasonal statistics
        p_grid_all = PROJECT_ROOT / "data/processed/hcho/hcho_seasonal_grid.parquet"
        if p_grid_all.exists():
            con = duckdb.connect()
            season_stats = con.execute(f"""
            SELECT 
                season,
                ROUND(AVG(hcho_umol_m2), 1) as mean_hcho,
                ROUND(MAX(hcho_umol_m2), 1) as peak_hcho,
                SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END) as anomaly_count,
                ROUND(AVG(FRP_MW), 1) as mean_frp
            FROM read_parquet('{p_grid_all}')
            WHERE hcho_available = 1
            GROUP BY season
            ORDER BY mean_hcho DESC
            """).fetchdf()
            con.close()
            
            fig_season_hcho = px.bar(
                season_stats,
                x="season",
                y="mean_hcho",
                color="mean_hcho",
                color_continuous_scale="Viridis",
                text="mean_hcho",
                labels={"mean_hcho": "National Mean HCHO (μmol/m²)", "season": "Season"}
            )
            fig_season_hcho.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=20, b=20),
                coloraxis_showscale=False
            )
            fig_season_hcho.update_traces(texttemplate='%{text:.1f}', textposition='outside')
            st.plotly_chart(fig_season_hcho, use_container_width=True)

    with h_tab4:
        st.markdown("#### 🔬 Atmospheric Precursor Chemistry & Source Attribution")
        st.markdown(r"""
        <div class='sci-disclosure'>
            <b>1. Photochemical Mechanism:</b><br/>
            Formaldehyde (HCHO) is an intermediate product formed during the atmospheric oxidation of non-methane volatile organic compounds (NMVOCs) initiated by the hydroxyl radical ($\text{OH}$) and ozone ($\text{O}_3$):<br/>
            $$\text{NMVOC} + \text{OH} + \text{O}_2 \longrightarrow \text{RO}_2 + \text{H}_2\text{O}$$
            $$\text{RO}_2 + \text{NO} \longrightarrow \text{RO} + \text{NO}_2 \longrightarrow \text{HCHO} + \text{HO}_2$$
            With an atmospheric photochemical lifetime of approximately <b>2 to 6 hours</b> during daytime, elevated HCHO columns indicate localized or recent VOC emissions.
            <br/><br/>
            <b>2. Source Distinction:</b><br/>
            • <b>Biogenic Emissions:</b> Tropical deciduous and evergreen forest canopies (Western Ghats, Northeast India) emit isoprene ($\text{C}_5\text{H}_8$) in direct proportion to solar irradiance and surface temperature. Peaks in Pre-Monsoon (MAM).<br/>
            • <b>Pyrogenic Stubble Burning:</b> Crop residue fires in Northwest India release reactive alkenes, alkynes, and aromatics, oxidizing into sharp HCHO anomalies co-located with high Fire Radiative Power (FRP). Peaks in Post-Monsoon (ON).<br/>
            • <b>Industrial Refining Corridors:</b> Fugitive VOC emissions from petrochemical refineries (Jamnagar) and energy basins (Singrauli) produce persistent, year-round elevated column densities without pyrogenic fire signatures.
            <br/><br/>
            <b>3. Mandatory Remote Sensing Disclosure:</b><br/>
            TROPOMI observations represent <b>integrated tropospheric column densities</b> ($\mu\text{mol/m}^2$ or $10^{15}\ \text{molec/cm}^2$), integrated from the Earth's surface to the tropopause. They do <b>not</b> measure breathing-height ground concentrations and are <b>never</b> combined with particulate AQI metrics.
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; font-size: 13px;'>"
    "🇮🇳 <b>VayuDrishti | India-Wide Hourly AQI Prediction System</b> • "
    "Developed with Google DeepMind Antigravity • Academic Machine Learning Course Project"
    "</div>",
    unsafe_allow_html=True
)
