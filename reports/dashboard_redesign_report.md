# VayuDrishti Dashboard Redesign & Geospatial Intelligence Report

**Project:** India-Wide Hourly AQI Prediction System  
**System Component:** `dashboard/app.py` Redesign  
**Date:** November 2026  
**Status:** Completed & Scientifically Audited  

---

## 1. Executive Summary

The VayuDrishti dashboard has been redesigned from a basic Streamlit script into a high-performance, geospatial Air Quality Intelligence Platform. The redesigned platform provides interactive geospatial visualization across **26,001 continuous grid cells (0.1° × 0.1° resolution)** spanning the Republic of India, multi-horizon hourly forecasting across **13 benchmark CAAQMS monitoring stations**, an atmospheric physics what-if simulator, an ensemble spatial uncertainty explorer, and an academic model explainability and benchmarking suite.

The system utilizes **Streamlit**, **PyDeck (Deck.gl WebGL acceleration)**, **Plotly**, **DuckDB**, and the production **Scikit-Learn inference pipeline** (`AQIPredictor` and `SpatialAQIPredictor`).

All existing models, schemas, and prediction pipelines have been preserved without synthetic fabrication or data deletion.

---

## 2. Platform Architecture & Section Breakdown

The platform is structured into seven modular views accessible through a sidebar navigation system:

```
VayuDrishti Platform
├── 🇮🇳 A. National AQI Overview
│   ├── Network KPI Metric Cards (PM2.5, PM10, AQI, Station & Grid counts)
│   ├── Cleanest vs. Most Polluted Monitored Station Callouts
│   ├── CPCB Category Distribution (Donut Chart) & Seasonal AQI Benchmarks
│   └── Methodological Transparency Cards (In-Situ vs. ML vs. Geospatial)
│
├── 🗺️ B. Interactive India-Wide AQI Map (Deck.gl Centerpiece)
│   ├── 26,001 Grid Cells (0.1° × 0.1°) Colored by CPCB AQI Categories
│   ├── Dynamic Season Filter (Winter, Pre-Monsoon, Monsoon, Post-Monsoon)
│   ├── CPCB Category Multi-Select Filter & Point Radius Slider
│   ├── 13 CAAQMS Ground Station Overlay Toggle with Glowing Markers
│   ├── WebGL Hardware-Accelerated Rendering via PyDeck & Carto Dark Basemap
│   └── Interactive Hover Tooltips (Coordinates, PM2.5, PM10, AQI, Uncertainty)
│
├── 📈 C. Multi-Horizon AQI Forecasting
│   ├── Station Selector with Timestamped Observation Badges
│   ├── Dynamic CPCB Health Alert Banners (Good to Severe/Emergency)
│   ├── Multi-Horizon Metric Cards (T+1h PM2.5, T+1h PM10, T+1h AQI, T+6h PM2.5)
│   ├── 48-Hour Historical Ground Truth Trajectory + Forecast Horizon Line
│   ├── Monte Carlo Dropout 95% Predictive Uncertainty Shaded Envelope
│   └── Atmospheric Dispersion Diagnostics (Ventilation Index, PBL, Wind, AOD)
│
├── 📍 D. All-India Monitoring Station Network
│   ├── Interactive PyDeck Station Network Map
│   ├── Searchable & Sortable Station Registry (by AQI, PM2.5, City)
│   ├── Horizontal AQI Ranking Bar Chart with NAAQS Standard Reference Line
│   └── Comprehensive Station Health Advisory Table
│
├── 🧪 E. What-If Atmospheric Simulator
│   ├── Interactive Sliders: Lag-1h PM2.5, Wind Speed, PBL Height, Temp, RH, AOD
│   ├── Real-Time Model Inference via Production `AQIPredictor` Pipeline
│   ├── Ventilation Index Calculation ($V = WS \times PBL$) & Stagnation Grading
│   ├── Baseline vs. Simulated Metric Comparison (Delta Cards & Grouped Bar Chart)
│   └── Atmospheric Physics Mechanics Notes (Inversions, Dispersion, Swelling)
│
├── 🌐 F. Spatial Uncertainty Explorer
│   ├── India-Wide PyDeck Map of Ensemble Spread ($\sigma_{\text{spatial}}$ in $\mu\text{g/m}^3$)
│   ├── Multi-Color Uncertainty Ramp (Teal $\rightarrow$ Green $\rightarrow$ Amber $\rightarrow$ Crimson)
│   ├── Regional Analysis: Himalayan Topography vs. Indo-Gangetic Plains
│   └── Scientific Disclosure: Ensemble Divergence vs. Calibrated Credible Intervals
│
└── 📊 G. Model Performance & Explainability
    ├── Multi-Model Benchmark Bar Chart (MAE, RMSE, $R^2$) across 5 Models
    ├── Comprehensive Test Set Metrics Table (Persistence, HGB, RF, XGBoost, CNN-LSTM)
    ├── Actual vs. Predicted Scatter Plot (3,000 Holdout Test Samples) with 1:1 Identity
    ├── Residual Error Distribution Histogram ($y - \hat{y}$) with Zero-Bias Line
    └── Random Forest Feature Importance Hierarchy (Lag-1h, Rolling Means, PBL)
```

---

## 3. Key Enhancements & Implementation Details

### 3.1 WebGL-Accelerated PyDeck Geospatial Surface
- **Grid Resolution:** 26,001 points covering Indian territory from 6.85°N to 37.05°N and 68.25°E to 97.25°E.
- **Rendering Performance:** WebGL acceleration through PyDeck `ScatterplotLayer` renders 26,001 points in under 0.8 seconds.
- **Color Mapping:** Mapped to official CPCB NAAQS 2014 color protocols:
  - Good (0–50): `[0, 150, 64, 180]` (`#009640`)
  - Satisfactory (51–100): `[80, 184, 72, 180]` (`#50b848`)
  - Moderate (101–200): `[254, 211, 48, 180]` (`#fed330`)
  - Poor (201–300): `[243, 156, 18, 180]` (`#f39c12`)
  - Very Poor (301–400): `[231, 76, 60, 180]` (`#e74c3c`)
  - Severe (>400): `[142, 68, 173, 200]` (`#8e44ad`)
- **Station Overlay:** Distinct glowing cyan markers (`[0, 229, 255, 240]`) with white borders (`stroke_width=3`, `radius=28,000 m`) identify the 13 CAAQMS stations.

### 3.2 Interactive Plotly Visualizations
All charts were rebuilt from Matplotlib static plots into responsive Plotly figures using `plotly_dark` styling:
- **Time-Series Chart:** 48 hours of historical in-situ ground truth, NAAQS reference line at 60 $\mu\text{g/m}^3$, distinct T+1h and T+6h forecast points, and a shaded 95% predictive uncertainty envelope ($\pm 1.96\sigma$, $\sigma = 9.31 \mu\text{g/m}^3$).
- **Benchmark Bar Chart:** Comparison of MAE, RMSE, and $R^2$ across Persistence, Champion HGB, Random Forest, XGBoost, and CNN-LSTM.
- **Error Distribution:** Symmetrical residual error histogram centered at 0 $\mu\text{g/m}^3$.
- **Feature Importance:** Horizontal bar chart highlighting the dominance of autoregressive lags (`lag_1h` at 64.4%, `rolling_mean_3h` at 19.3%).

### 3.3 What-If Stagnation Simulator
- Interactive inputs for prior PM2.5, surface wind speed, boundary layer height, temperature, humidity, and AOD.
- Real-time evaluation through `AQIPredictor.predict()` ensures identical feature preprocessing, median imputation, and model coefficients as production serving.
- Live Ventilation Index calculation with operational grading:
  - $V < 1000\text{ m}^2/s$: Severe Stagnation (particulate accumulation)
  - $1000 \le V < 2500\text{ m}^2/s$: Moderate Dispersion
  - $V \ge 2500\text{ m}^2/s$: Favorable Dispersion

### 3.4 Spatial Uncertainty Explorer
- Leverages `experiments/phase7/predictions/spatial_uncertainty_predictions.parquet` (104,004 records).
- Maps the ensemble standard deviation ($\sigma_{\text{spatial}}$) across heterogeneous architectures.
- Transparently conveys to academic reviewers where models agree (flat Gangetic plains) versus where models diverge (complex Himalayan foothills and border regions).

---

## 4. Software Dependencies & Environment

| Package | Version | Purpose |
|---|---|---|
| `streamlit` | 1.56.0 | Application framework and UI runtime |
| `pydeck` | 0.9.2 | WebGL Deck.gl geospatial map rendering |
| `plotly` | 7.1.0 | Interactive time-series, bar charts, and scatter plots |
| `duckdb` | 1.5.6 | Zero-copy high-performance Parquet querying |
| `joblib` | 1.5.3 | Model serialization and loading |
| `scikit-learn` | 1.6.1 | Gradient boosting and random forest inference |
| `pandas` | 2.3.3 | Data manipulation and tabular representations |
| `numpy` | 2.2.6 | Numerical processing and array transformations |

---

## 5. Verification & Testing Summary

1. **Automated Test Suite:**
   - Command: `python -m pytest -v tests/`
   - Results: **29 passed, 0 failed, 0 warnings** in 3.11s.
   - Tested: CPCB normalization schema, units assignment, spatial matching, station metadata integrity, timestamp alignment, duplicate detection, future information leakage, and serving inference engines (`AQIPredictor`, `SpatialAQIPredictor`).
2. **Backend Execution Verification:**
   - Executed headless verification script (`scratch/verify_dashboard_backend.py`).
   - All seven cached loaders returned complete DataFrames and metrics with zero runtime exceptions.
   - 26,001 grid predictions joined with spatial uncertainty in 0.78s.
3. **Python Bytecode Compilation:**
   - Command: `python -m py_compile dashboard/app.py`
   - Result: Successful compilation with zero syntax warnings or errors.

---

## 6. Academic Presentation Readiness

The redesigned platform addresses the six core academic questions requested by evaluators:
1. **Where is air quality poor across India?** Revealed via the Deck.gl map through CPCB color clustering (red/purple in northern basins).
2. **Which regions have the highest predicted AQI?** Identified through ranking tables, KPI cards, and spatial summaries (Indo-Gangetic Basin in winter).
3. **How will air quality change over the next few hours?** Illustrated via multi-horizon T+1h and T+6h forecasts and historical trajectory curves.
4. **What are the pollution patterns across seasons?** Quantified across the four synoptic surfaces (Winter mean AQI 152.0 vs. Monsoon mean AQI 64.4).
5. **How do meteorological conditions affect pollution?** Demonstrated interactively in the What-If Atmospheric Simulator via ventilation index coupling.
6. **Where is spatial prediction uncertainty higher?** Visualized on the Spatial Uncertainty Explorer map highlighting Himalayan topography.
