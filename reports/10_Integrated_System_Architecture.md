# VayuDrishti: Integrated System Architecture

**Document Identifier:** `reports/10_Integrated_System_Architecture.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `dashboard/app.py`, `src/models/predict.py`, `src/features/feature_store.py`, `src/hcho/`  

---

## 1. System Philosophy: Unified Interface, Decoupled Analytics

The core architectural principle of VayuDrishti is **strict analytical decoupling behind a unified intelligence presentation**:

```mermaid
graph TD
    subgraph "Data Storage Layer (Apache Parquet & Joblib)"
        D1["data/processed/station_hourly_feature_store.parquet (204k rows)"]
        D2["data/processed/spatial_aqi_predictions.parquet (104k rows)"]
        D3["data/processed/hcho/hcho_seasonal_grid.parquet (104k rows)"]
        D4["data/processed/hcho/hcho_hotspot_clusters.parquet (29 rows)"]
        D5["data/processed/hcho/frp_lag_analysis.parquet (16 rows)"]
        D6["data/processed/hcho/hcho_backward_trajectories.parquet (51 rows)"]
        M1["models/champion_pm25_model.joblib"]
        M2["models/pm10_model.joblib"]
        M3["models/spatial_pm25_model.joblib"]
    end

    subgraph "Analytical Services Layer"
        P1["AQIPredictor Service (src/models/predict.py)"]
        P2["Spatial Grid Inferencer"]
        P3["Atmospheric What-If Simulator"]
        P4["HCHO Intelligence Suite (src/hcho/)"]
    end

    subgraph "Presentation Layer (Streamlit Dashboard)"
        UI1["1. National Overview & Live Gauges"]
        UI2["2. India-Wide Spatial AQI Heatmap (26k Cells)"]
        UI3["3. Multi-Horizon Station Forecasting (1h & 6h)"]
        UI4["4. CPCB Station Network Health Diagnostic"]
        UI5["5. Atmospheric What-If Policy Simulator"]
        UI6["6. Spatial Uncertainty & Disagreement Explorer"]
        UI7["7. Comparative Model Performance Benchmarks"]
        UI8["8. Satellite HCHO Hotspot & Source Intelligence"]
    end

    D1 --> P1
    M1 --> P1
    M2 --> P1
    D2 --> P2
    M3 --> P2
    P1 --> P3
    D3 --> P4
    D4 --> P4
    D5 --> P4
    D6 --> P4

    P1 --> UI1
    P2 --> UI2
    P1 --> UI3
    D1 --> UI4
    P3 --> UI5
    P2 --> UI6
    D1 --> UI7
    P4 --> UI8
```

---

## 2. Directory and Repository Layout

The codebase is organized in accordance with modern Python production standards:

```
India_AQI_Prediction/
├── dashboard/
│   └── app.py                      # Production Streamlit Web Dashboard (8 Modules)
├── data/
│   ├── processed/                  # Verified feature stores and prediction matrices
│   │   ├── hcho/                   # Preprocessed TROPOMI HCHO products and clusters
│   │   ├── official_aqi_labels.parquet
│   │   ├── spatial_aqi_predictions.parquet
│   │   ├── spatial_grid_daily_features.parquet
│   │   └── station_hourly_feature_store.parquet
│   └── raw/                        # Ingested ground truth, ERA5, and AOD files
├── experiments/                    # Phase 7 comparative modeling artifacts & logs
├── models/                         # Serialized Scikit-learn, XGBoost, and Scaler models
├── notebooks/                      # 5 Verified, fully executed Jupyter Notebooks
├── reports/                        # Complete technical documentation suite
├── src/
│   ├── data_collection/            # CPCB collector, parser, and normalization
│   ├── features/                   # Feature engineering, KD-Tree crosswalk
│   ├── hcho/                       # HCHO pipeline (DOAS, Z-Score, DBSCAN, FRP)
│   └── models/                     # Training, inference, and serving classes
└── tests/                          # 36 Automated Pytest unit & integration tests
```

---

## 3. High-Performance In-Memory Caching Architecture

To deliver sub-second response times on complex spatial datasets (104,004 rows and 26,001-cell polygons), `dashboard/app.py` leverages Streamlit's two-tier caching decorators:

1. **Resource Caching (`@st.cache_resource`):**
   - Serialized machine learning models (`joblib.load`) and prediction engines (`AQIPredictor()`) are instantiated **once** upon server boot and shared across all user sessions, eliminating redundant model deserialization overhead.
2. **Data Caching (`@st.cache_data`):**
   - Heavy Parquet files are read into Arrow tables and cached in memory. Data transforms, seasonal filtering, and category mapping execute instantly without triggering disk I/O.
