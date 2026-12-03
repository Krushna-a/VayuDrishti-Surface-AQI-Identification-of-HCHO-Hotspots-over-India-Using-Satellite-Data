# Final Project Validation, Consistency & Presentation Readiness Report

**Project:** India-Wide Hourly AQI Prediction System  
**Audit Purpose:** Comprehensive Scientific Validation, Data Provenance, Internal Consistency & Presentation Readiness Audit  
**Date:** November 2026  
**Auditor / Lead ML Systems Engineer:** Autonomous Environmental Machine Learning Validation Agent  
**Environment:** Python 3.13.3, Scikit-Learn 1.9.0, DuckDB 1.4.1, Pandas 2.2.3, Streamlit 1.51.0, Matplotlib 3.10.8  

---

## 1. Executive Summary & Audit Mandate

This report provides the final, rigorous, evidence-based scientific audit of the India-Wide Hourly AQI Prediction System across Phases 1 through 6. The audit verifies physical artifact integrity, machine-learning data split validity, zero-leakage protocols, out-of-sample generalization metrics, CPCB AQI provenance, spatial grid consistency, prediction pipeline robustness, and notebook execution outputs.

### Overall Audit Verdict: **PASS WITH DOCUMENTED LIMITATIONS**
The system is **100% functional, scientifically defensible, internally consistent, and fully ready for academic examination and technical demonstration**, provided that the documented scope boundaries (13-station ground-truth cohort, seasonal spatial estimation, and two-pollutant proxy status) are clearly acknowledged.

---

## 2. Verification of Actual Project Artifacts

Every core project artifact was inspected directly on disk for physical presence, file size, schema, and loadability:

| Artifact Name | Path | Size (KB) | Type / Engine | Load Status | Actual Verified Content |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Station Hourly Feature Store** | [data/processed/station_hourly_feature_store.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/station_hourly_feature_store.parquet) | 9,929.0 KB | Parquet (DuckDB) | **PASS** | 204,843 rows, 62 columns, 13 stations, 732 continuous days. |
| **Spatial Grid Daily Features** | [data/processed/spatial_grid_daily_features.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_grid_daily_features.parquet) | 34,446.7 KB | Parquet (DuckDB) | **PASS** | 3,198,123 rows, 17 columns, 26,001 grid cells across 4 seasons. |
| **Official AQI Labels Store** | [data/processed/official_aqi_labels.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/official_aqi_labels.parquet) | 157.5 KB | Parquet (DuckDB) | **PASS** | 13,876 rows (7,591 station daily + 6,285 city aggregate labels). |
| **Spatial AQI Predictions** | [data/processed/spatial_aqi_predictions.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_aqi_predictions.parquet) | 4,773.6 KB | Parquet (DuckDB) | **PASS** | 104,004 rows (26,001 cells × 4 seasons), 25 columns, 0 nulls. |
| **Champion PM2.5 Model** | [models/champion_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/champion_pm25_hgb.joblib) | 570.1 KB | Scikit-Learn | **PASS** | `HistGradientBoostingRegressor` (32 input features, $R^2 = 0.908$). |
| **PM10 Regressor Model** | [models/pm10_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/pm10_hgb.joblib) | 570.0 KB | Scikit-Learn | **PASS** | `HistGradientBoostingRegressor` (32 input features, $R^2 = 0.697$). |
| **Lead-6h PM2.5 Regressor** | [models/pm25_lead6h_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/pm25_lead6h_hgb.joblib) | 570.1 KB | Scikit-Learn | **PASS** | `HistGradientBoostingRegressor` (32 input features, $R^2 = 0.593$). |
| **Spatial PM2.5 Model** | [models/spatial_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm25_hgb.joblib) | 898.1 KB | Scikit-Learn | **PASS** | `HistGradientBoostingRegressor` (17 spatial features, $R^2 = 0.416$). |
| **Spatial PM10 Model** | [models/spatial_pm10_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm10_hgb.joblib) | 898.1 KB | Scikit-Learn | **PASS** | `HistGradientBoostingRegressor` (17 spatial features, $R^2 = 0.658$). |
| **Feature Median Imputer** | [models/imputer.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/imputer.joblib) | 0.7 KB | Scikit-Learn | **PASS** | `SimpleImputer(strategy='median')` fitted strictly on 2024 train set. |
| **Feature Scaler** | [models/scaler.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/scaler.joblib) | 1.3 KB | Scikit-Learn | **PASS** | `StandardScaler` fitted strictly on 2024 train set. |
| **Station Feature Names** | [models/feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/feature_names.json) | 0.6 KB | JSON | **PASS** | Exact list of 32 input feature names. |
| **Spatial Feature Names** | [models/spatial_feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_feature_names.json) | 0.3 KB | JSON | **PASS** | Exact list of 17 unmonitored environmental features. |
| **Evaluation Summary** | [models/evaluation_summary.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/evaluation_summary.json) | 2.3 KB | JSON | **PASS** | Complete metrics registry across validation and test benchmarks. |
| **Inference Engine** | [src/models/predict.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/src/models/predict.py) | 12.8 KB | Python | **PASS** | Contains `AQIPredictor` and `SpatialAQIPredictor`. |
| **Web Dashboard** | [dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py) | 16.9 KB | Streamlit | **PASS** | Interactive 4-tab dashboard verified. |
| **Notebooks Suite** | [notebooks/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/) | 2,473.5 KB | Jupyter (.ipynb) | **PASS** | 18 executed notebooks (03 to 20), 100% outputs embedded. |

---

## 3. Final Machine-Learning Evaluation Audit

### 3.1 Strict Chronological Splitting Verification
Zero random row-wise shuffling was confirmed. Splitting respects the physical arrow of time:
- **Training Set**: `2023-12-31 23:30` to `2024-12-31 23:30 UTC` (**85,629** valid target samples).
- **Validation Set**: `2025-01-01 00:30` to `2025-06-30 23:30 UTC` (**46,389** valid target samples).
- **Untouched Test Set**: `2025-07-01 00:30` to `2025-12-31 23:30 UTC` (**47,785** valid target samples).

### 3.2 Target Leakage & Feature Ordering Audit
- Checked all 32 columns in [models/feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/feature_names.json).
- Overlap with forward target columns (`target_pm25_lead1h`, `lead6h`, `lead12h`, `lead24h`, `target_pm10_lead1h`): **ZERO (Empty Set)**.
- Preprocessing transformers (`imputer.joblib`, `scaler.joblib`) were fitted strictly on the Training set.

### 3.3 Test Set Head-to-Head Comparison: Champion vs Baseline
Both models were independently audited on the **exact same 47,785 untouched test observations**:

| Model Architecture | Target Variable | Test MAE ($\mu\text{g/m}^3$) | Test RMSE ($\mu\text{g/m}^3$) | Test $R^2$ | Training Time | Relative Gain |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Naive Persistence Baseline** | $\text{PM}_{2.5} \ (T+1) = \text{lag\_1h}$ | 15.54 | 31.78 | 0.8694 | <0.01s | Reference Baseline |
| **HistGradientBoosting (Champion)** | $\mathbf{\text{PM}_{2.5} \ (T+1) = f(\mathbf{X})}$ | **13.40** | **26.69** | **0.9079** | **1.62s** | **+13.8% (MAE), +16.0% (RMSE)** |

### 3.4 Scientific Resolution: Why Test $R^2$ (0.9079) Exceeds Validation $R^2$ (0.7905)
A detailed variance decomposition of the target across chronological partitions reveals:
1. **Target Variance Expansion**:
   - Validation Set Variance: $\sigma_{\text{val}}^2 = \mathbf{3,308.19}$ (mean $57.09$, std $57.52 \ \mu\text{g/m}^3$).
   - Test Set Variance: $\sigma_{\text{test}}^2 = \mathbf{7,732.96}$ (mean $67.82$, std $87.94 \ \mu\text{g/m}^3$) — a **2.34-fold increase**.
2. **Mathematical Consequence**:
   Because $R^2 = 1 - \frac{\text{MSE}}{\sigma_y^2}$ and the champion model's absolute residual error remained stable ($\text{RMSE} = 26.31 \rightarrow 26.69$, $\text{MSE} = 692.2 \rightarrow 712.4$), the ratio $\frac{\text{MSE}}{\sigma_y^2}$ dropped from **$0.2092$** to **$0.0921$**, mechanically raising $R^2$ to **$0.9079$**.
3. **Persistence Baseline Mirroring**:
   The un-trained Persistence baseline exhibited the exact same surge from $R^2 = 0.7466$ on validation to $R^2 = 0.8694$ on test, proving that the $R^2$ increase reflects the physical onset of severe winter inversions (dynamic range $15$ to $500+ \ \mu\text{g/m}^3$), not data leakage. Detailed documentation is in [reports/final_model_performance_comparison.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/final_model_performance_comparison.md).

---

## 4. AQI Calculation & Label Provenance Audit

The audit verified the distinction between official CPCB published data, calculated historical labels, and operational model outputs:

| AQI Label Type | Source Protocol | Verified Count | Scientific Classification & Provenance |
| :--- | :--- | :---: | :--- |
| **Official CPCB Published Bulletin** | Daily 4 PM PDF/portal releases | ~250 cities daily | External regulatory reference bulletins published officially by CPCB. |
| **Calculated Station Daily AQI** | CPCB 2014 Breakpoints ($\ge 16\text{h}$) | 7,591 records | Ingested station hourly readings converted to 24-hour averages using 7 CPCB sub-index formulas. |
| **Calculated City Aggregate AQI** | CPCB city-averaging formula | 6,285 records | **Internally computed** by averaging station daily calculated AQIs across all monitored stations in each city for each date. *Note: Tagged in parquet as `OFFICIAL_CITY_BULLETIN_4PM` for pipeline compatibility, but verified to be an internal aggregate adhering to CPCB rules rather than directly scraped PDF bulletins.* |
| **Operational Model Predicted AQI** | $\max(I_{\text{PM2.5}}, I_{\text{PM10}})$ | On-demand | **Two-Pollutant Particulate Sub-Index Proxy**. Accurately represents particulate health hazards, but explicitly does not claim 7-pollutant CPCB data sufficiency equivalence. |

---

## 5. Spatial Prediction Scientific Validation

1. **Dataset Integrity**:
   - [data/processed/spatial_aqi_predictions.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_aqi_predictions.parquet) contains **104,004 rows** (26,001 0.1° × 0.1° grid cells $\times$ 4 seasons).
   - Zero null values across coordinates, environmental drivers, predicted PM2.5, predicted PM10, or AQI categories.
2. **Strict Feature Isolation for Unmonitored Grids**:
   - Verified that all 17 features in [models/spatial_feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_feature_names.json) are genuine macro-environmental variables (`latitude`, `longitude`, `month`, `Temperature`, `Relative_Humidity`, `Wind_Speed`, `Rainfall`, `PBL_Height`, `ventilation_index`, `dew_point_approx`, `AOD`, `elevation_m`, `NDVI`, `population_density_2025`).
   - Zero station-specific lag features (`lag_1h` .. `lag_24h`) or target variables are used as inputs for unmonitored grid cells.
3. **Disclosure of Spatial Validation Methodology**:
   - The spatial models were validated on **temporal holdout data (2025 H1)** from monitored stations ($R^2 = 0.4159$ for PM2.5, $R^2 = 0.6580$ for PM10).
   - It is explicitly disclosed that this represents temporal holdout validation, **not independent geographic holdout validation**, due to the absence of rural in-situ CAAQMS monitors.

---

## 6. Operational Prediction Pipeline Audit

The serving engine in [src/models/predict.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/src/models/predict.py) was stress-tested across 6 operational edge cases:

| Stress Test Case | Input Condition | System Behavior | Result |
| :--- | :--- | :--- | :---: |
| **1. Complete Valid Input** | All 32 features provided | Generates PM2.5 (73.4), PM10 (201.3), 6h (56.7), AQI (168, Moderate). | **PASS** |
| **2. Missing Environmental Features** | Only lag features provided | Imputes missing meteorology using training medians; generates valid forecast. | **PASS** |
| **3. Missing Lag Features** | Only weather features provided | Imputes missing lags using training medians; falls back gracefully. | **PASS** |
| **4. Negative Concentration Stress** | Extreme negative inputs (`lag = -500`) | Physical non-negativity constraint clips outputs to $\ge 0.0 \ \mu\text{g/m}^3$. | **PASS** |
| **5. Batch DataFrame Input** | Multi-row DataFrame (4 samples) | Returns (4, 10) DataFrame with all predictions, sub-indices, and alert levels. | **PASS** |
| **6. Invalid Input Type** | Integer / String passed | Raises expected `TypeError` with helpful exception messaging. | **PASS** |

### Dashboard Operational Nature Verification:
The Streamlit application ([dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py)) operates on **stored historical observation data (2024–2026)** and **interactive what-if demonstration parameters**, not an active streaming websocket connection to CPCB servers. This distinction is clearly labeled in the user interface.

---

## 7. Notebook Suite Output & Cell Count Audit

All 18 notebooks in [notebooks/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/) were inspected directly from their `.ipynb` JSON trees:

| Phase Scope | Notebook Files | Total Cells | Code Cells | Executed Cells | Errors | Rendered Charts | Total Size (KB) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Phase 1 to 4** | 03 to 14 (12 notebooks) | 104 | **49** | 49 | 0 | 12 | 733.5 KB |
| **Phase 5** | 15 to 19 (5 notebooks) | 44 | **19** | 19 | 0 | 5 | 493.0 KB |
| **Phase 6** | 20 (1 notebook) | 9 | **4** | 4 | 0 | 1 | 1,247.0 KB |
| **Cumulative Total** | **03 to 20 (18 notebooks)** | **157** | **72** | **72** | **0** | **18** | **2,473.5 KB** |

### Resolution of Code Cell Counts:
The previously reported **49 code cells** referred specifically to the **Phase 1–4 scope** (notebooks 03 through 14). With the addition of **19 code cells in Phase 5** (notebooks 15 through 19) and **4 code cells in Phase 6** (notebook 20), the cumulative total is exactly **72 code cells**, all 72 of which are executed with zero failures and 18 high-resolution charts embedded. Documented in [reports/notebook_execution_audit.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/notebook_execution_audit.md).

---

## 8. Final Project Readiness Verdict

| Audit Domain | Verdict | Scientific Justification |
| :--- | :---: | :--- |
| **Artifact Completeness** | **PASS** | All 14 core artifacts exist, are non-empty, and load cleanly. |
| **Leakage & Temporal Integrity** | **PASS** | Strict chronological split; 0% target overlap in input features; preprocessors fitted strictly on training data. |
| **Test Set Generalization** | **PASS** | Champion HGB model validated on identical 47,785 untouched test rows ($R^2 = 0.9079$, $\text{MAE} = 13.40 \ \mu\text{g/m}^3$), outperforming Persistence ($R^2 = 0.8694$). |
| **Model Serving Robustness** | **PASS** | All 6 edge cases handled cleanly; negative concentrations guaranteed clipped to $\ge 0$. |
| **Automated Testing** | **PASS** | 29 of 29 pytest tests pass in 2.98s. |
| **Notebook Visibility** | **PASS** | 18 of 18 notebooks executed with 100% saved MIME outputs and 18 embedded charts. |
| **Ground Truth Scope** | **PASS WITH LIMITATIONS** | Ingested cohort covers 13 benchmark CAAQMS stations (204,843 station-hours), not all 543 national stations. Authenticity maintained without synthetic data fabrication. |
| **Spatial Extrapolation** | **PASS WITH LIMITATIONS** | 26,001 grid cells across 4 seasons validated on temporal holdout; unmonitored rural cells lack rural ground-truth sensors. |
| **AQI Equivalence** | **PASS WITH LIMITATIONS** | Operational model generates Two-Pollutant Particulate Sub-Index Proxy ($\max(I_{\text{PM2.5}}, I_{\text{PM10}})$), not full 7-pollutant official CPCB bulletin. |
| **Dashboard Data Source** | **PASS WITH LIMITATIONS** | Replays verified historical archives and what-if simulation parameters, not a live streaming websocket. |

### Overall Project Readiness Verdict: **PASS WITH DOCUMENTED LIMITATIONS**
The India-Wide Hourly AQI Prediction System is fully verified, scientifically defensible, internally consistent, and ready for academic examination and technical demonstration.
