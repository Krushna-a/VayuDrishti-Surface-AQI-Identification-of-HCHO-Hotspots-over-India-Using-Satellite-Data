# Model-Ready Dataset Readiness & Splitting Protocol Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 4 — Data Quality Improvement, Coverage Expansion & Final Dataset Preparation  
**Date:** November 2026  
**Auditor / Engineer:** Autonomous Environmental Data Engineering Agent  

---

## 1. Executive Summary

This report establishes the final specifications, data dictionaries, and chronological partitioning strategy for the model-ready feature stores prepared during Phase 4. All datasets have passed automated physical validation and zero-leakage tests, certifying them for supervised model development in Phase 5.

---

## 2. Model-Ready Datasets Overview

```mermaid
graph LR
    subgraph Processed Data Layer
        A[Dataset A: Station Hourly Feature Store<br>204,843 rows x 62 cols]
        B[Dataset B: Spatial Grid Daily Features<br>3,198,123 rows x 17 cols]
        C[Official AQI Regulatory Labels<br>13,876 rows x 13 cols]
    end

    subgraph Phase 5 Modeling Pipeline
        A --> Split{Chronological Split}
        Split --> Train[Train Set: 2024 Full Year<br>102,900 rows (50.2%)]
        Split --> Val[Validation Set: 2025 H1<br>51,570 rows (25.2%)]
        Split --> Test[Test Set: 2025 H2 - 2026<br>50,373 rows (24.6%)]
        
        B -.-> SpatialGen[India-wide Grid Generalization]
        C -.-> RegulatoryEval[NAAQS Bulletin Benchmark Evaluation]
    end
```

---

## 3. Data Dictionary: Dataset A (`station_hourly_feature_store.parquet`)

**File Path:** [data/processed/station_hourly_feature_store.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/station_hourly_feature_store.parquet)  
**Total Records:** 204,843 rows | **Total Columns:** 62 columns  

| Column Group | Column Name | Type | Physical Range / Units | Description & Predictive Role |
| :--- | :--- | :--- | :--- | :--- |
| **Identification** | `station_id` | VARCHAR | `site_118` .. `site_5103` | Unique CPCB monitoring station identifier |
| | `station_name` | VARCHAR | Text | Human-readable station descriptor |
| | `city`, `state` | VARCHAR | Categorical | Municipal and state administrative boundaries |
| | `latitude`, `longitude`| DOUBLE | $8.51^\circ - 34.08^\circ\text{N}$, $69.60^\circ - 94.91^\circ\text{E}$ | Geodetic station coordinates (WGS84) |
| | `grid_latitude`, `grid_longitude` | DOUBLE | 0.1° resolution | Nearest matched 0.1° environmental grid coordinates |
| | `grid_match_distance_km` | DOUBLE | $0.21 - 12.18\text{ km}$ (Median $4.24\text{ km}$) | Haversine distance from station to matched grid center |
| | `timestamp_utc`, `timestamp_ist` | TIMESTAMP | 2024-01-01 to 2026-01-01 | Dual-timezone timestamps (+05:30 offset) |
| **Ground Truth (Inputs & Lags)** | `PM25`, `PM10`, `NO2`, `SO2`, `CO`, `O3`, `NH3` | DOUBLE | $\mu\text{g/m}^3$ (except CO in $\text{mg/m}^3$) | Standardized hourly mean concentration ($\ge 50\%$ sufficiency) |
| | `pm25_coverage`, `pm10_coverage` | DOUBLE | $0.50 - 1.00$ | Proportion of valid 15-minute readings in the hour |
| **Temporal Features** | `hour`, `day`, `day_of_week`, `month`, `season` | INT / VARCHAR | $0-23$, $1-31$, $0-6$, $1-12$, 4 seasons | Standard calendar decompositions |
| | `is_weekend` | INT | $0 \text{ or } 1$ | Binary flag indicating Saturday or Sunday |
| | `sin_hour`, `cos_hour` | DOUBLE | $[-1.0, 1.0]$ | Harmonic cyclical encoding of diurnal cycle ($\sin/\cos(2\pi H/24)$) |
| | `sin_month`, `cos_month`| DOUBLE | $[-1.0, 1.0]$ | Harmonic cyclical encoding of annual cycle ($\sin/\cos(2\pi M/12)$) |
| **Environmental Features** | `Temperature` | DOUBLE | $12.76 - 46.13^\circ\text{C}$ | Non-leaking midday ambient temperature |
| | `Relative_Humidity` | DOUBLE | $8.79 - 99.73\%$ | Non-leaking midday relative humidity |
| | `Wind_Speed` | DOUBLE | $0.04 - 9.46\text{ m/s}$ | Non-leaking midday surface wind speed |
| | `Rainfall` | DOUBLE | $0.00 - 184.2\text{ mm/day}$ | Non-leaking 24-hour precipitation accumulation |
| | `PBL_Height` | DOUBLE | $112.4 - 4,280.0\text{ m}$ | Non-leaking planetary boundary layer mixing depth |
| | `ventilation_index` | DOUBLE | $4.5 - 38,400.0\text{ m}^2/\text{s}$ | Atmospheric ventilation ($WS \times PBL$ dispersion capacity) |
| | `dew_point_approx` | DOUBLE | $-5.0 - 35.0^\circ\text{C}$ | Surface dew point temperature ($T - (100 - RH)/5$) |
| | `AOD` | DOUBLE | $0.005 - 2.951$ | Multi-angle satellite Aerosol Optical Depth |
| | `aod_scan_count` | BIGINT | $0, 1, 2$ | Number of valid clear-sky satellite passes in day |
| **Static Geography** | `elevation_m` | DOUBLE | $12.0 - 890.0\text{ m}$ | Station elevation above mean sea level |
| | `NDVI` | DOUBLE | $0.082 - 0.710$ | Normalized Difference Vegetation Index |
| | `LULC_class` | VARCHAR | Categorical | Land use / land cover classification |
| | `population_density_2025` | DOUBLE | $480.0 - 29,400.0\text{ people/km}^2$ | High-resolution urban population density |
| **Availability & Provenance** | `aod_available`, `meteo_available` | INT | $0 \text{ or } 1$ | Explicit observability indicator flags |
| | `environmental_feature_lag_days` | INT | $1 \text{ (if } H < 14) \text{ or } 0 \text{ (if } H \ge 14)$ | Non-leaking causality indicator |
| | `source_provider` | VARCHAR | Categorical | Monitoring agency (`CPCB`, `DPCC`, `MPCB`, etc.) |
| | `feature_source_timestamp` | TIMESTAMP | Processing time | Full audit trail provenance |
| **Historical Lags** | `lag_1h`, `lag_2h`, `lag_3h`, `lag_6h`, `lag_12h`, `lag_24h` | DOUBLE | $\mu\text{g/m}^3$ | Backward historical PM2.5 concentrations at $T-k$ |
| **Rolling Window Statistics** | `rolling_mean_3h`, `rolling_mean_6h`, `rolling_mean_24h` | DOUBLE | $\mu\text{g/m}^3$ | Backward moving averages strictly preceding hour $T$ |
| **Multi-Horizon Targets ($y$)** | `target_pm25_lead1h` | DOUBLE | $\mu\text{g/m}^3$ | **Primary Target:** 1-hour ahead PM2.5 ($T+1\text{h}$) |
| | `target_pm25_lead6h` | DOUBLE | $\mu\text{g/m}^3$ | Multi-horizon target: 6-hour ahead PM2.5 ($T+6\text{h}$) |
| | `target_pm25_lead12h`| DOUBLE | $\mu\text{g/m}^3$ | Multi-horizon target: 12-hour ahead PM2.5 ($T+12\text{h}$) |
| | `target_pm25_lead24h`| DOUBLE | $\mu\text{g/m}^3$ | Multi-horizon target: 24-hour ahead PM2.5 ($T+24\text{h}$) |
| | `target_pm10_lead1h` | DOUBLE | $\mu\text{g/m}^3$ | Secondary Target: 1-hour ahead PM10 ($T+1\text{h}$) |

---

## 4. Chronological Splitting Protocol

> [!WARNING]
> **Strict Prohibition:** Under no circumstances may random row-wise splitting (`train_test_split(shuffle=True)`) or k-fold cross-validation be applied to time-series air quality data. Random shuffling leaks past and future temporal states, destroying real-world predictive validity.

### 4.1 Chronological Partition Boundaries

| Partition Role | Calendar Period | Duration | Station-Hours | Share (%) | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Training Set** | 2024-01-01 00:00 to 2024-12-31 23:00 | 366 days (leap year) | **102,900** | $50.23\%$ | Model parameter estimation & learning across full annual seasonal cycle. |
| **Validation Set** | 2025-01-01 00:00 to 2025-06-30 23:00 | 181 days | **51,570** | $25.18\%$ | Hyperparameter tuning, early stopping, and feature selection. |
| **Test Set** | 2025-07-01 00:00 to 2026-01-01 23:00 | 185 days | **50,373** | $24.59\%$ | Final unbiased generalization evaluation and regulatory benchmark scoring. |

All 13 stations are present across all three chronological partitions, guaranteeing consistent spatial evaluation.

---

## 5. Machine Learning Models & Evaluation Plan for Phase 5

### 5.1 Model Taxonomy
1. **Persistence & Moving Average Baselines:**
   - Persistence ($y_{T+1} = \text{lag\_1h}$)
   - Historical diurnal mean ($y_{T+1} = \text{rolling\_mean\_24h}$)
2. **Linear & Regularized Baselines:**
   - Ordinary Least Squares (OLS) Linear Regression
   - Ridge & Lasso Regression ($\ell_2 / \ell_1$ penalties)
3. **Tree-Based Ensembles:**
   - Random Forest Regressor
   - LightGBM Regressor (native handling of missing AOD values)
   - XGBoost Regressor
4. **Sequence & Temporal Deep Learning Models (Optional/Advanced):**
   - Temporal Convolutional Network (TCN) or GRU/LSTM recurrent models

### 5.2 Primary Evaluation Metrics
- **Continuous Regression Metrics:**
  - Root Mean Squared Error (RMSE) in $\mu\text{g/m}^3$
  - Mean Absolute Error (MAE) in $\mu\text{g/m}^3$
  - Mean Absolute Percentage Error (MAPE)
  - Coefficient of Determination ($R^2$)
- **Regulatory AQI Classification Metrics:**
  - Sub-index conversion of predicted $\hat{y}$ to official 6 CPCB AQI categories
  - Multi-class Accuracy and Macro F1-Score
  - High-pollution episode detection recall (Poor, Very Poor, Severe categories)

---

## 6. Certification Sign-Off

The datasets in `data/processed/` are formally certified:
- Zero data leakage detected.
- All columns adhere to physical and domain boundaries.
- Chronological partitions are strictly separated.
- The project is approved to proceed to **Phase 5: Machine Learning Model Development, Training and Evaluation**.
