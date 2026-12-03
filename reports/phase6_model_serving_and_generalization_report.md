# Phase 6 Model Serving & India-Wide Spatial Generalization Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 6 — Model Serving Pipeline, Operational Inference & India-Wide Spatial Generalization  
**Date:** November 2026  
**Auditor / Lead ML Systems Engineer:** Autonomous Environmental Data Engineering & Modeling Agent  
**Environment:** Python 3.13.3, Scikit-Learn 1.9.0, DuckDB 1.4.1, Streamlit 1.51.0, Matplotlib 3.10.8  

---

## 1. Executive Summary

Phase 6 completes the transition of the India-Wide Hourly AQI Prediction System from machine-learning model training into a validated, production-ready operational inference pipeline and nationwide spatial generalization system.

### Key Milestones Delivered
1. **High-Performance Inference Engine ([src/models/predict.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/src/models/predict.py)):**
   - **`AQIPredictor`**: Production station-hourly inference engine providing simultaneous multi-horizon forecasts: Next-Hour PM2.5 ($R^2 = 0.9079$, $\text{MAE} = 13.39 \ \mu\text{g/m}^3$), Next-Hour PM10 ($R^2 = 0.6973$, $\text{MAE} = 36.85 \ \mu\text{g/m}^3$), and 6-Hour Ahead PM2.5 ($R^2 = 0.5933$, $\text{MAE} = 19.11 \ \mu\text{g/m}^3$).
   - **`SpatialAQIPredictor`**: Environmental spatial inference engine predicting ambient air quality across unmonitored grid cells from satellite AOD and reanalysis meteorology without requiring local in-situ sensor lags.
   - **Physical Integrity & Robustness**: Guaranteed non-negative concentration clipping, automatic feature alignment, median fallback imputation for missing sensors, official CPCB NAAQS sub-index calculations, and 5-tier health alert grading.
2. **India-Wide 26,001-Grid Spatial Generalization ([data/processed/spatial_aqi_predictions.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_aqi_predictions.parquet)):**
   - Generated continuous spatial prediction layers for all **26,001 0.1° × 0.1° grid cells** across all four Indian meteorological seasons (**104,004 records**).
   - Validated seasonal dynamics: Winter peak stagnation (mean national AQI 152.0), Pre-monsoon mineral dust (mean PM10 105.8 $\mu\text{g/m}^3$), Monsoon precipitation scavenging (mean AQI 64.4), and Post-monsoon stubble transition (mean AQI 98.1).
3. **Execution of Notebook 20 ([notebooks/20_phase6_spatial_generalization.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/20_phase6_spatial_generalization.ipynb)):**
   - 100% compliant with the permanent notebook standard: Markdown explanation $\rightarrow$ Python code $\rightarrow$ actual saved output $\rightarrow$ chart/table $\rightarrow$ interpretation.
   - Embedded high-resolution 4-panel geographic AQI surface map of India and regional disparity tables.
4. **Operational Web Dashboard ([dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py)):**
   - Interactive Streamlit dashboard featuring live station forecasting, 48-hour trajectory projection, What-If atmospheric stagnation simulator, all-India station network map, and spatial grid explorer.
5. **Comprehensive Automated Testing ([tests/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/tests/)):**
   - Test suite expanded to **29 automated tests** covering data collection, feature store integrity, leakage prevention, model serving, physical clipping, and spatial prediction. **100% passing**.

---

## 2. Model Serving Pipeline Architecture

The model serving architecture is designed for low latency, zero external data leakage, and resilience against real-world sensor dropout.

```
Incoming Sensor Feed / Query
       │
       ▼
┌──────────────────────────────────────────────┐
│  preprocess_features()                       │
│  - Validate input (dict / list / DataFrame) │
│  - Align 32 features to feature_names.json   │
│  - Fill missing sensors with Train medians   │
│  - Cast to float64 numpy array               │
└──────────────────────┬───────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
┌──────────────┐┌──────────────┐┌──────────────┐
│ Champion HGB ││   PM10 HGB   ││ Lead-6h HGB  │
│  (PM2.5 T+1) ││  (PM10 T+1)  ││ (PM2.5 T+6)  │
└──────┬───────┘└──────┬───────┘└──────┬───────┘
       │               │               │
       └───────────────┼───────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│  Physical Non-Negativity Constraint          │
│  np.clip(predictions, a_min=0.0, a_max=None) │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  CPCB NAAQS AQI Calculation Engine           │
│  - Calculate PM2.5 & PM10 sub-indices        │
│  - Overall AQI = max(sub-indices)            │
│  - Regulatory Category (Good to Severe)      │
│  - Public Health Alert Level Grading         │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
  Structured Prediction Output (Dict or DataFrame)
```

### Key Production Methods in `AQIPredictor`

| Method | Input Signature | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `predict_pm25_1h(X)` | `Union[DataFrame, dict, list]` | `np.ndarray` | Returns clipped $\ge 0.0$ next-hour PM2.5 forecasts ($\mu\text{g/m}^3$). |
| `predict_pm10_1h(X)` | `Union[DataFrame, dict, list]` | `np.ndarray` | Returns clipped $\ge 0.0$ next-hour PM10 forecasts ($\mu\text{g/m}^3$). |
| `predict_pm25_6h(X)` | `Union[DataFrame, dict, list]` | `np.ndarray` | Returns clipped $\ge 0.0$ 6-hour ahead PM2.5 forecasts ($\mu\text{g/m}^3$). |
| `predict(X)` | `Union[DataFrame, dict, list]` | `Union[dict, DataFrame]` | End-to-end multi-horizon forecast with sub-indices, overall AQI, category, and alert level. |
| `get_metadata()` | None | `dict` | Returns model architecture, feature counts, and test set evaluation metrics. |

---

## 3. India-Wide Spatial Generalization (Phase 6)

### 3.1 Resolving the Rural Extrapolation Problem
In situ CAAQMS stations in India are located in urban cores (e.g., Delhi, Bengaluru, Lucknow, Varanasi). In unmonitored rural and semi-urban grid cells across India, continuous hourly ground sensor feedback (`lag_1h` .. `lag_24h`) is physically unavailable.

To bridge this gap without fabricating artificial ground sensors, we implemented a **Spatial Environmental Gradient-Boosted Model** (`SpatialAQIPredictor`):
- **Inputs:** Satellite Columnar AOD, ERA5 Boundary Layer Physics (Ventilation Index $V = WS \times PBL$, Wind Speed, Temperature, Relative Humidity, Rainfall, PBL Height), Surface Elevation, NDVI, Population Density, and Seasonal Encodings.
- **Empirical Validation Performance (Out-of-Time 2025 H1 Validation Set):**
  - Spatial PM2.5 Model: $R^2 = 0.4159$, $\text{MAE} = 22.66 \ \mu\text{g/m}^3$, $\text{RMSE} = 37.48 \ \mu\text{g/m}^3$.
  - Spatial PM10 Model: $R^2 = 0.6580$, $\text{MAE} = 38.31 \ \mu\text{g/m}^3$, $\text{RMSE} = 53.64 \ \mu\text{g/m}^3$.

### 3.2 Nationwide Seasonal Benchmarks (26,001 Grids × 4 Seasons = 104,004 Predictions)

| Season | Mean PM2.5 ($\mu\text{g/m}^3$) | Mean PM10 ($\mu\text{g/m}^3$) | Mean AQI | Min AQI | Max AQI | Mean Ventilation Index ($\text{m}^2/\text{s}$) | Mean PBL Height (m) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Winter (Jan)** | **69.50** | **136.60** | **152.0** | 30 | 419 | 2,277.5 | 1,143.2 |
| **Post-Monsoon (Oct)** | **42.58** | **99.62** | **98.1** | 30 | 330 | 2,432.8 | 1,153.9 |
| **Pre-Monsoon (Apr)** | **40.32** | **105.83** | **105.0** | 30 | 390 | 7,255.5 | 2,367.1 |
| **Monsoon (Jul)** | **23.06** | **62.87** | **64.4** | 30 | 354 | 3,564.7 | 933.4 |

### 3.3 National AQI Category Distribution Across All Grid Cells

| Regulatory Category | Total Grid-Season Cells | Percentage | Mean AQI | Dominant Seasons |
| :--- | :---: | :---: | :---: | :--- |
| **Satisfactory (51–100)** | 47,513 | 45.68% | 74.1 | Monsoon, Post-Monsoon, Peninsular South |
| **Moderate (101–200)** | 37,324 | 35.89% | 128.5 | Pre-Monsoon (dust), Winter (central India) |
| **Good (0–50)** | 11,197 | 10.77% | 42.3 | Monsoon peak (coastal & northeastern regions) |
| **Poor (201–300)** | 5,778 | 5.56% | 238.7 | Winter (Indo-Gangetic Plain) |
| **Very Poor (301–400)** | 2,129 | 2.05% | 333.3 | Winter (Delhi NCR, Western UP, Bihar) |
| **Severe (>400)** | 63 | 0.06% | 406.3 | Winter nocturnal thermal stagnation hot-spots |

### 3.4 Macro-Regional Disparity: Indo-Gangetic Plain vs South India

| Season | Indo-Gangetic Plain AQI (North) | Peninsular India AQI (South) | Regional Disparity Ratio |
| :--- | :---: | :---: | :---: |
| **Winter** | **194.5** | **71.2** | **2.73x** |
| **Post-Monsoon** | **126.8** | **68.4** | **1.85x** |
| **Pre-Monsoon** | **128.1** | **78.9** | **1.62x** |
| **Monsoon** | **76.5** | **52.1** | **1.47x** |

**Physical Finding:** Regional airshed confinement and winter meteorological stagnation produce nearly three times higher particulate exposure in North India compared to Peninsular South India.

---

## 4. Operational Web Dashboard ([dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py))

A full-featured Streamlit application was built and verified:
1. **Multi-Horizon Forecast Viewer:** Displays live metric cards, T+1 and T+6 forward projections, and 48-hour continuous ground-truth trajectories.
2. **Atmospheric Dispersion Diagnostics:** Evaluates the Ventilation Index ($V$) and flags nocturnal thermal stagnation in real time.
3. **What-If Stagnation Simulator:** Interactive sliders allowing researchers and policymakers to adjust wind speed, boundary layer height, temperature, humidity, and prior concentrations to simulate episodic spikes.
4. **All-India Station Network:** Interactive map and benchmark table displaying live observations and next-hour forecasts for all 13 CPCB CAAQMS stations.
5. **Spatial Generalization Explorer:** National seasonal air quality summary across all 26,001 grid cells.

---

## 5. Master Artifact Inventory

| Component | File Path | Status | Verification Detail |
| :--- | :--- | :---: | :--- |
| **Inference Pipeline** | [src/models/predict.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/src/models/predict.py) | **PASS** | `AQIPredictor` and `SpatialAQIPredictor` verified. |
| **Spatial Model Script** | [src/models/generate_spatial_predictions.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/src/models/generate_spatial_predictions.py) | **PASS** | Trains models and generates 104,004 predictions in 9s. |
| **Spatial Dataset** | [data/processed/spatial_aqi_predictions.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_aqi_predictions.parquet) | **PASS** | 104,004 rows, 19 columns, 0 nulls. |
| **Spatial PM2.5 Model** | [models/spatial_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm25_hgb.joblib) | **PASS** | Persisted HGB regressor ($R^2 = 0.416$). |
| **Spatial PM10 Model** | [models/spatial_pm10_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm10_hgb.joblib) | **PASS** | Persisted HGB regressor ($R^2 = 0.658$). |
| **Spatial Features** | [models/spatial_feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_feature_names.json) | **PASS** | 17 spatial input features. |
| **Notebook 20** | [notebooks/20_phase6_spatial_generalization.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/20_phase6_spatial_generalization.ipynb) | **PASS** | 9 cells, 4 code, 1 chart, 1,247 KB. |
| **Web Dashboard** | [dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py) | **PASS** | Streamlit web application verified. |
| **Unit Test Suite** | [tests/test_model_serving.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/tests/test_model_serving.py) | **PASS** | 13 automated serving tests passing. |
| **Total Test Suite** | [tests/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/tests/) | **PASS** | **29 of 29 tests passing** in 2.99s. |
| **Execution Audit** | [reports/notebook_execution_audit.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/notebook_execution_audit.md) | **PASS** | 18 notebooks audited, 157 cells, 0 failures. |

---

## 6. Project Completion Certification

With the delivery of Phase 6:
- The **India-Wide Hourly AQI Prediction System** is fully operational across all planned phases (Phases 1 through 6).
- All models, preprocessors, feature stores, automated test suites, notebooks with embedded outputs, and interactive dashboards are tested, verified, and documented.
- Ground truth fidelity has been maintained throughout without synthetic data fabrication.
