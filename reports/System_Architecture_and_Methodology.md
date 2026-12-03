# System Architecture and Methodology

**Project:** VayuDrishti – India-Wide Air Quality Intelligence Platform  
**Document:** `reports/System_Architecture_and_Methodology.md`  
**Date:** November 2026  
**Audience:** B.Tech Students, Faculty Evaluators, and System Architects  

---

## 1. System Overview & Dual-Engine Decoupling

VayuDrishti is designed around an **asymmetric dual-engine architecture** that completely isolates particulate Air Quality Index (AQI) forecasting from satellite Formaldehyde (HCHO) hotspot intelligence.

```mermaid
graph TD
    subgraph "Engine A: Station & Spatial AQI Machine Learning"
        A1["CPCB CAAQMS In-Situ Ground Truth<br/>(13 Stations, 204,843 Hours)"] --> A2["Temporal Autoregressive Feature Store<br/>(Lags 1h-24h, Rolling Means 3h-24h)"]
        A3["ERA5 Meteorology & MODIS AOD<br/>(Wind, PBL, VI, Elevation, Population)"] --> A2
        A2 --> A4["Model Training & Serving Engine<br/>(HistGradientBoosting, RF, XGBoost, CNN-LSTM)"]
        A4 --> A5["Station Multi-Horizon Forecasts<br/>(T+1h, T+6h, CPCB AQI Proxy)"]
        A4 --> A6["Spatial Grid Inference Engine<br/>(26,001 Grids across India)"]
    end

    subgraph "Engine B: Satellite HCHO Hotspot Intelligence"
        B1["Sentinel-5P / TROPOMI S5P_OFFL_L2__HCHO<br/>(DOAS Column Retrieval, qa_value >= 0.5)"] --> B2["Geospatial Gridding & Quality Screening<br/>(26,001 Cells x 4 Seasons)"]
        B2 --> B3["Statistical Anomaly Detector<br/>(Standardized Z-Score: Z = (X-μ)/σ)"]
        B3 --> B4["Geospatial DBSCAN Clustering<br/>(Haversine Metric, eps=65km, MinPts=6)"]
        B5["NASA FIRMS Thermal Fire Data<br/>(Fire Radiative Power MW)"] --> B6["FRP-HCHO Lag Cross-Correlation<br/>(r(τ) for τ = 0..7 Days)"]
        B7["ERA5 Atmospheric Wind Vectors (u, v)"] --> B8["48-Hour Backward Kinematic Advection<br/>(Upwind Source Corridor Tracing)"]
        B4 --> B9["Hotspot Registry & Classification<br/>(Biogenic, Agricultural, Industrial)"]
        B6 --> B9
        B8 --> B9
    end

    subgraph "Unified Visualization & Intelligence Platform (VayuDrishti)"
        A5 --> C1["Streamlit Application Runtime<br/>(dashboard/app.py)"]
        A6 --> C1
        B9 --> C1
        C1 --> D1["1. National AQI Overview"]
        C1 --> D2["2. India-Wide AQI Map (Deck.gl)"]
        C1 --> D3["3. Multi-Horizon Forecast"]
        C1 --> D4["4. Monitoring Station Network"]
        C1 --> D5["5. Atmospheric What-If Simulator"]
        C1 --> D6["6. Spatial Uncertainty Explorer"]
        C1 --> D7["7. Model Benchmarks & Explainability"]
        C1 --> D8["8. HCHO Hotspot Intelligence"]
    end
```

### Architectural Guarantees:
1. **Zero Feature Cross-Contamination:** HCHO is never passed to the AQI models as a training feature or predictor.
2. **Distinct Physical Metrics:** AQI is reported on the dimensionless CPCB 0–500 scale based on near-surface PM2.5 and PM10 ($\mu\text{g/m}^3$). HCHO is reported as tropospheric column number density ($\mu\text{mol/m}^2$).
3. **Independent Runtime Fail-Safety:** If satellite HCHO data is unavailable or undergoing reprocessing, all AQI forecasting, station monitoring, and simulator modules remain 100% operational.

---

## 2. Detailed Subsystem Flowcharts

### 2.1 Subsystem 1: Data Collection Pipeline
```mermaid
flowchart TD
    S1["Raw Data Acquisition Sources"] --> S2["CPCB CAAQMS Repository<br/>(Vonter Releases 2024-2026)"]
    S1 --> S3["Copernicus Climate Data Store<br/>(ERA5 Hourly Reanalysis)"]
    S1 --> S4["NASA Earthdata / LAADS DAAC<br/>(MODIS MCD19A2 MAIAC AOD)"]
    S1 --> S5["ESA Copernicus Data Space<br/>(Sentinel-5P TROPOMI HCHO)"]
    
    S2 --> V1["Range & Spike Sanity Validation<br/>(POLLUTANT_LIMITS)"]
    S3 --> V2["Grid Alignment & Metric Extraction<br/>(WS, PBL, VI, Temp, RH)"]
    S4 --> V3["AOD Quality Filtering & Aggregation<br/>(qa_value, aod_available)"]
    S5 --> V4["TROPOMI DOAS Quality Filtering<br/>(qa_value >= 0.5)"]
    
    V1 --> P1["Normalized In-Situ Parquet Store"]
    V2 --> P2["Gridded Environmental Feature Store"]
    V3 --> P2
    V4 --> P3["Gridded HCHO Observation Store"]
```
*Explanation:* Raw observations are streamed or downloaded from official sources, validated against physical sanity boundaries, and saved in columnar Apache Parquet format.

---

### 2.2 Subsystem 2: Data Preprocessing & Cleaning Pipeline
```mermaid
flowchart TD
    D1["Raw In-Situ Station Telemetry"] --> D2["Timestamp Standardization<br/>(Coordinated Universal Time -> IST UTC+5:30)"]
    D2 --> D3["Duplicate Detection & Resolution<br/>(station_id x timestamp uniqueness)"]
    D3 --> D4["Missing Interval Accounting<br/>(Continuous 1-hour grid generation)"]
    D4 --> D5["Physical Range Filtering<br/>(PM2.5: 0-1000 μg/m³, PM10: 0-2000 μg/m³)"]
    D5 --> D6["Station Metadata Alignment<br/>(Coordinates, City, State, Provider)"]
    D6 --> D7["Cleaned In-Situ Observation Store"]
```
*Explanation:* Missing time intervals are made explicit, duplicate readings are reconciled, and physical concentration bounds are applied.

---

### 2.3 Subsystem 3: Feature Store Engineering Pipeline
```mermaid
flowchart TD
    F1["Cleaned In-Situ Hourly Observations"] --> F2["Autoregressive Lags Generation<br/>(lag_1h, lag_2h, lag_3h, lag_6h, lag_12h, lag_24h)"]
    F1 --> F3["Rolling Window Statistics<br/>(rolling_mean_3h, 6h, 24h)"]
    F1 --> F4["Cyclical Temporal Encodings<br/>(sin/cos hour, sin/cos month, is_weekend)"]
    
    F5["Spatial KD-Tree Crosswalk<br/>(Station Coordinates -> 0.1° Grid)"] --> F6["Environmental Merging<br/>(Temperature, RH, Wind Speed, PBL, VI, AOD)"]
    
    F2 --> F7["Feature Matrix Alignment<br/>(32 Candidate Features)"]
    F3 --> F7
    F4 --> F7
    F6 --> F7
    F7 --> F8["Feature Store Parquet<br/>(station_hourly_feature_store.parquet)"]
```
*Explanation:* Computes causal autoregressive lags and rolling statistics, encodes periodic diurnal and annual cycles, and joins meteorological reanalysis data using spatial KD-Trees.

---

### 2.4 Subsystem 4: AQI Model Training & Evaluation Pipeline
```mermaid
flowchart TD
    M1["Station Hourly Feature Store<br/>(204,843 Samples)"] --> M2["Strict Chronological Splitting<br/>(Zero Future Data Leakage)"]
    M2 --> M3["Training Set: 2024 Records<br/>(144,389 Samples)"]
    M2 --> M4["Validation Set: Early 2025<br/>(30,454 Samples)"]
    M2 --> M5["Holdout Test Set: Late 2025-2026<br/>(30,000 Samples)"]
    
    M3 --> T1["Median Imputer & Robust Scaler"]
    T1 --> T2["Hyperparameter Optimization<br/>(GridSearchCV / Early Stopping)"]
    T2 --> T3["Model Training Benchmarks<br/>• Naive Persistence Baseline<br/>• Ridge Regression<br/>• HistGradientBoosting (Champion)<br/>• Random Forest (Tuned)<br/>• XGBoost (Early Stopping)<br/>• CNN-LSTM Deep Learning"]
    
    T3 --> E1["Comprehensive Test Evaluation<br/>(MAE, RMSE, R², MAPE, Bias)"]
    E1 --> E2["Model Serialization<br/>(champion_pm25_hgb.joblib)"]
```
*Explanation:* Enforces time-based splitting, fits median imputers and scalers on training splits only, trains multiple machine learning and deep learning architectures, and evaluates them on a strictly chronological holdout test set.

---

### 2.5 Subsystem 5: Real-Time Station Inference Pipeline
```mermaid
flowchart TD
    I1["Target Station Telemetry / What-If Scenario"] --> I2["Feature Alignment & Imputation<br/>(AQIPredictor.preprocess_features)"]
    I2 --> I3["champion_pm25_hgb.joblib<br/>(Predict Next-Hour PM2.5)"]
    I2 --> I4["pm10_hgb.joblib<br/>(Predict Next-Hour PM10)"]
    I2 --> I5["pm25_lead6h_hgb.joblib<br/>(Predict 6-Hour PM2.5)"]
    
    I3 --> C1["CPCB Piecewise Sub-Index Formula<br/>(calculate_sub_index)"]
    I4 --> C2["CPCB Piecewise Sub-Index Formula<br/>(calculate_sub_index)"]
    
    C1 --> C3["Composite AQI Determination<br/>AQI = max(I_PM2.5, I_PM10)"]
    C2 --> C3
    
    C3 --> R1["Prominent Pollutant Identification"]
    C3 --> R2["CPCB Category & Alert Grading<br/>(Good, Satisfactory, Moderate, Poor, Very Poor, Severe)"]
    
    I5 --> O1["Extended Multi-Horizon Projection"]
    R1 --> O2["Output Forecast Package"]
    R2 --> O2
    O1 --> O2
```
*Explanation:* Takes input features, runs multi-model inference, applies CPCB breakpoint formulas, determines dominant pollutants, and generates health advisories.

---

### 2.6 Subsystem 6: India-Wide 26,001-Grid Spatial Inference Pipeline
```mermaid
flowchart TD
    G1["26,001 Geospatial Grid Points<br/>(0.1° x 0.1° Resolution)"] --> G2["Synoptic Environmental Reanalysis<br/>(ERA5 Meteorolgy, MODIS AOD, Elevation, NDVI, Pop)"]
    G2 --> G3["Spatial Preprocessing<br/>(No local ground lags used)"]
    G3 --> G4["spatial_pm25_hgb.joblib"]
    G3 --> G5["spatial_pm10_hgb.joblib"]
    
    G4 --> S1["Predicted PM2.5 Surface"]
    G5 --> S2["Predicted PM10 Surface"]
    
    S1 --> S3["CPCB Regulatory Mapping<br/>(Predicted AQI & Category)"]
    S2 --> S3
    
    G3 --> U1["Multi-Model Spatial Ensemble<br/>(HGB, RF, XGBoost)"]
    U1 --> U2["Ensemble Standard Deviation (σ_spatial)"]
    
    S3 --> F1["spatial_aqi_predictions.parquet"]
    U2 --> F2["spatial_uncertainty_predictions.parquet"]
```
*Explanation:* Computes continuous air quality surfaces for all 26,001 grid cells across India without requiring in-situ sensor lags, calculating both concentration and ensemble disagreement.

---

### 2.7 Subsystem 7: HCHO Hotspot Intelligence Pipeline
```mermaid
flowchart TD
    H1["Sentinel-5P TROPOMI HCHO Column Data<br/>(Level 2/3 Product, DOAS Retrieval)"] --> H2["Quality Gate: qa_value >= 0.5<br/>(Invalid pixels retained as NaN, not zero)"]
    H2 --> H3["0.1° Spatial Gridding across India<br/>(26,001 Grid Cells x 4 Seasons)"]
    H3 --> H4["Seasonal Baseline Computation<br/>(Baseline Mean μ, Std Dev σ)"]
    H4 --> H5["Standardized Z-Score Anomaly Detection<br/>Z_i = (X_i - μ) / σ"]
    H5 --> H6["Anomaly Gating: Z >= 2.0 (p < 0.023)"]
    
    H6 --> C1["DBSCAN Spatial Clustering<br/>(Spherical Haversine Metric, eps=65km, MinPts=6)"]
    C1 --> C2["Cluster Summaries & Hotspot Ranking<br/>Rank = Mean_Z * log2(Pixel_Count + 1)"]
    
    F1["NASA FIRMS Satellite Thermal Observations"] --> L1["FRP-HCHO Lag Cross-Correlation<br/>r(τ) for τ = 0..7 Days"]
    W1["ERA5 Atmospheric Wind Vectors (u, v)"] --> T1["48-Hour Backward Kinematic Advection<br/>dx/dt = -v(x, t)"]
    
    C2 --> S1["Multi-Criteria Source Classification<br/>• Agricultural Residue Burning<br/>• Biogenic Isoprene Emission<br/>• Industrial Petrochemical Emission<br/>• Urban Mixed Transport"]
    L1 --> S1
    T1 --> S1
    S1 --> OUT["HCHO Intelligence Output Datasets"]
```
*Explanation:* Ingests satellite formaldehyde observations, screens quality, identifies statistical anomalies, clusters contiguous regional plumes using spherical Haversine DBSCAN, computes fire radiative power lag correlations, and calculates backward wind trajectories.

---

### 2.8 Subsystem 8: Integrated Dashboard Inference & Visualization
```mermaid
flowchart TD
    V1["User Browser / Streamlit Runtime"] --> V2["Sidebar Navigation Dispatcher"]
    
    V2 --> D1["1. National AQI Overview (KPIs, Best/Worst Stations, Donut Chart)"]
    V2 --> D2["2. India-Wide AQI Map (Deck.gl 26,001 Grids, Station Overlay)"]
    V2 --> D3["3. Multi-Horizon Forecast (48h Trajectory, Plotly, MC Uncertainty)"]
    V2 --> D4["4. Monitoring Station Network (13 Stations Map, Search, Sort Table)"]
    V2 --> D5["5. Atmospheric What-If Simulator (Interactive Sliders, Live Pipeline)"]
    V2 --> D6["6. Spatial Uncertainty Explorer (Deck.gl Ensemble Spread Map)"]
    V2 --> D7["7. Model Benchmarks & Explainability (Metrics, Scatter, Residuals)"]
    V2 --> D8["8. HCHO Hotspot Intelligence (TROPOMI Map, Clusters, FRP Lag, Trajectories)"]
    
    D1 --> UI["Hardware-Accelerated WebGL & Plotly User Interface"]
    D2 --> UI
    D3 --> UI
    D4 --> UI
    D5 --> UI
    D6 --> UI
    D7 --> UI
    D8 --> UI
```
*Explanation:* Serves all eight analytical modules through Streamlit, utilizing PyDeck for WebGL-accelerated map layers and Plotly for responsive time-series and diagnostic charts.
