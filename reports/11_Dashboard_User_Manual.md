# VayuDrishti: Dashboard User Manual

**Document Identifier:** `reports/11_Dashboard_User_Manual.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Target Module:** `dashboard/app.py`  

---

## 1. Launching the Web Platform

To launch the interactive VayuDrishti dashboard on a local workstation:

```bash
# Activate python virtual environment (if applicable)
.\.venv\Scripts\Activate.ps1

# Launch Streamlit server
python -m streamlit run dashboard/app.py
```

The application initializes the model cache and starts serving at `http://localhost:8501`.

---

## 2. Walkthrough of the Eight Functional Modules

### Module 1: National Overview & Real-Time Gauges
- **Purpose:** Provides executive summary metrics and national pollution alert levels.
- **Visuals:** Metric cards displaying current national mean $\text{PM}_{2.5}$, $\text{PM}_{10}$, estimated AQI, and the total count of active CPCB stations reporting in the benchmark store.
- **Interactive Control:** Filter by geographical zone (North, South, East, West, Central).

### Module 2: India-Wide Spatial AQI Heatmap (26,001 Grid Cells)
- **Purpose:** Visualizes estimated surface air quality across all 26,001 grid cells at $0.1^\circ$ resolution (~$11.1\text{ km}$).
- **Visuals:** GPU-accelerated PyDeck 3D hexagonal/grid column map color-coded by the official CPCB color palette (Green $\to$ Yellow $\to$ Orange $\to$ Red $\to$ Purple $\to$ Maroon).
- **Interactive Controls:**
  - **Season Selector:** Switch between Winter (DJF), Pre-Monsoon (MAM), Monsoon (JJAS), and Post-Monsoon (ON).
  - **Target Pollutant:** Toggle between Predicted $\text{PM}_{2.5}$, Predicted $\text{PM}_{10}$, and Calculated AQI.

### Module 3: Multi-Horizon Station Forecasting (1h & 6h Leads)
- **Purpose:** Generates forward-looking hourly pollution forecasts for individual monitoring sites.
- **Visuals:** Plotly interactive time series displaying historical ground observations alongside $t+1\text{h}$ and $t+6\text{h}$ machine learning forecasts with confidence bands.
- **Interactive Controls:**
  - **Station Selector:** Choose from the 13 benchmark stations (e.g., `site_1406` Rohini, `site_166` Anand Vihar).
  - **Forecast Horizon:** Toggle next-hour ($t+1\text{h}$) vs. 6-hour-ahead ($t+6\text{h}$) lead times.

### Module 4: CPCB Station Network Health Diagnostic
- **Purpose:** Evaluates sensor data integrity and data completeness across ground monitors.
- **Visuals:** Completeness heatmaps, missing data percentage bars, and physical range compliance audits.
- **Utility:** Enables municipal authorities to identify malfunctioning sensors requiring field maintenance.

### Module 5: Atmospheric What-If Policy Simulator
- **Purpose:** Allows environmental planners to simulate the impact of emission curbs and meteorological shifts.
- **Interactive Sliders:**
  - **Emission Perturbation ($\Delta_{\text{emis}}$):** $-50\%$ to $+50\%$ in steps of $5\%$.
  - **Wind Speed Delta ($\Delta_{WS}$):** $-5.0\text{ m/s}$ to $+5.0\text{ m/s}$.
  - **Boundary Layer Delta ($\Delta_{PBLH}$):** $-500\text{ m}$ to $+1000\text{ m}$.
  - **Rainfall Scavenging ($\Delta_P$):** $0\text{ mm}$ to $50\text{ mm}$.
- **Output:** Dynamic before-and-after gauge comparison with calculated delta ($\Delta \text{AQI}$) and category transition indicators.

### Module 6: Spatial Uncertainty & Disagreement Explorer
- **Purpose:** Displays model confidence and predictive variance across India.
- **Visuals:** Spatial standard deviation ($\sigma$) heatmaps derived from tree ensemble disagreement (HistGradientBoosting, Random Forest, XGBoost) and deep learning Monte Carlo Dropout.
- **Utility:** Flags geographic zones where predictions carry higher uncertainty due to sparse sensor density or steep mountain topography.

### Module 7: Comparative Model Performance Benchmarks
- **Purpose:** Academic evaluation dashboard presenting comparative model metrics.
- **Visuals:** Radar charts, error distribution histograms, and tabular comparisons across Naive Persistence, Ridge Regression, Tuned Random Forest, XGBoost, and Champion HistGradientBoosting.

### Module 8: Satellite HCHO Hotspot & Source Intelligence
- **Purpose:** Dedicated analytical portal for Sentinel-5P TROPOMI formaldehyde columns and emission source tracking.
- **Visuals:**
  - **TROPOMI Column Heatmap:** Continuous seasonal formaldehyde distribution across 26,001 grid cells.
  - **DBSCAN Hotspot Clusters:** 29 discovered regional clusters with geographic centroids and persistence ratings.
  - **FRP Cross-Lag Analysis:** Plotly correlation curve proving peak fire coupling ($r = 0.9792$ at $\tau = 1\text{ day}$ in Punjab).
  - **48-Hour Backward Trajectory:** Visual wind advection path tracing smoke transport down the Indo-Gangetic Plain into Delhi NCR.
