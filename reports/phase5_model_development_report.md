# Phase 5 Machine Learning Model Development & Evaluation Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 5 — Machine Learning Model Development, Training and Evaluation  
**Date:** November 2026  
**Auditor / Lead ML Engineer:** Autonomous Environmental Data Engineering & Modeling Agent  
**Environment:** Python 3.13.3, Scikit-Learn 1.9.0, XGBoost 3.1.1, DuckDB 1.4.1  

---

## 1. Executive Summary

Phase 5 has been completed successfully and fast-tracked into working machine-learning models. Reusing the verified model-ready feature stores from Phase 4, five baseline models and three advanced gradient-boosted tree architectures were developed, trained, cross-benchmarked on the **2025 H1 Validation Set**, and evaluated on the **untouched 2025 H2 – 2026 Test Set**.

### First Milestone Achieved
A working, high-performance next-hour PM2.5 prediction system has been established, evaluated, and persisted:
- **Champion Architecture:** Histogram-Based Gradient Boosting Regressor (`HistGradientBoostingRegressor`)
- **Untouched Test Generalization:** **$\text{MAE} = 13.39 \ \mu\text{g/m}^3$**, **$\text{RMSE} = 26.67 \ \mu\text{g/m}^3$**, **$R^2 = 0.9079$**, **$\text{MAPE} = 33.12\%$**
- **Regulatory AQI Category Classification Accuracy:** **$83.20\%$** (Macro $F_1 = 76.45\%$)
- **Saved Model Location:** [models/champion_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/champion_pm25_hgb.joblib)

---

## 2. Phase 4.1 Verification & Fast-Track Decisions

Prior to training, a focused verification was executed to ensure model validity while bypassing non-critical bottlenecks:

| Verification Item | Status | Finding & Action Taken |
| :--- | :---: | :--- |
| **Dataset A (Station-Hourly)** | **PASS** | 204,843 rows, 62 columns, 13 stations, 732 continuous calendar days. 88.37% valid next-hour targets. Ready for modeling. |
| **Dataset B (Spatial-Grid)** | **PASS WITH LIMITATIONS** | 3.19M rows covering all 4 seasons in 2024. Expanding to all 936 days was **skipped as non-critical** because station-level temporal ML experiments use Dataset A. |
| **AQI Label Provenance** | **PASS** | Confirmed distinction between calculated station daily AQI (7,591) and city 4 PM bulletins (6,285). Prioritized continuous concentration prediction first, converting to AQI via CPCB breakpoints. |
| **Data Leakage & Causality** | **PASS** | Lags use past information only (0 leakage rows). Preprocessing fitted strictly on Training set. Forward targets isolated from inputs $\mathbf{X}$. |
| **Geographic Scope** | **PASS WITH LIMITATIONS** | Confirmed 13 benchmark stations across North, South, East, and West India. Generalization limitation to unmonitored rural cells is formally documented. |

---

## 3. Chronological Dataset Split Protocol

To eliminate temporal data leakage, random row-wise shuffling was strictly banned. The data was partitioned along the physical arrow of time:

| Partition | Temporal Window | Duration | Samples | Target Mean | Model Purpose |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Training Set** | `2024-01-01 00:00` to `2024-12-31 23:00` | 366 days | **84,137** | $62.47 \ \mu\text{g/m}^3$ | Model fitting and parameter estimation across all 4 annual seasons. |
| **Validation Set** | `2025-01-01 00:00` to `2025-06-30 23:00` | 181 days | **45,649** | $66.18 \ \mu\text{g/m}^3$ | Model selection, hyperparameter tuning, and baseline comparison. |
| **Untouched Test Set**| `2025-07-01 00:00` to `2026-01-01 23:00` | 185 days | **47,854** | $64.39 \ \mu\text{g/m}^3$ | Final unbiased generalization evaluation and regulatory benchmark scoring. |

All 13 stations are consistently represented across all three chronological splits.

---

## 4. Model Benchmarking & Performance Comparison

### 4.1 Comparative Results on Validation Set (2025 H1)

| Model Category | Model Name | MAE ($\mu\text{g/m}^3$) | RMSE ($\mu\text{g/m}^3$) | $R^2$ Score | Training Time | Relative Gain over Persistence |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline 1** | Naive Persistence ($y_{T+1} = \text{lag\_1h}$) | 14.14 | 28.93 | 0.7466 | <0.01s | Reference Baseline |
| **Baseline 2** | Previous-Hour Lag ($y_{T+1} = \text{lag\_2h}$) | 19.82 | 39.41 | 0.5298 | <0.01s | -28.9% |
| **Baseline 3** | 24h Seasonal Naive ($y_{T+1} = \text{lag\_24h}$) | 24.75 | 53.87 | 0.1217 | <0.01s | -83.7% |
| **Linear 1** | OLS Linear Regression | 13.83 | 26.96 | 0.7799 | 0.12s | +4.5% ($R^2$) |
| **Linear 2** | Ridge Regression ($\alpha = 10.0$) | 13.84 | 26.96 | 0.7799 | 0.08s | +4.5% ($R^2$) |
| **Advanced 1** | Random Forest Regressor ($N=100$) | 13.37 | 27.05 | 0.7785 | 19.6s | +4.3% ($R^2$) |
| **Advanced 2** | XGBoost Regressor (`xgb.XGBRegressor`) | 13.42 | 28.81 | 0.7488 | 2.4s | +0.3% ($R^2$) |
| **Advanced 3 (Champion)**| **HistGradientBoostingRegressor** | **12.87** | **26.31** | **0.7905** | **1.6s** | **+5.9% ($R^2$), -9.0% MAE** |

### 4.2 Multi-Target and Multi-Horizon Extensions
The modeling pipeline was extended to coarse particulates and medium-range prediction:
- **PM10 Next-Hour (`target_pm10_lead1h`):** $\text{MAE} = 36.85 \ \mu\text{g/m}^3$, $\text{RMSE} = 58.73 \ \mu\text{g/m}^3$, $R^2 = 0.6973$.
- **PM2.5 6-Hour Horizon (`target_pm25_lead6h`):** $\text{MAE} = 19.11 \ \mu\text{g/m}^3$, $\text{RMSE} = 36.73 \ \mu\text{g/m}^3$, $R^2 = 0.5933$.

---

## 5. Untouched Test Set Evaluation (Champion Model)

The champion model (`HistGradientBoostingRegressor`) was evaluated on the **47,854 out-of-sample station-hours** of the untouched Test Set (July 1, 2025 to January 1, 2026):

```
========================================================================
CHAMPION MODEL EVALUATION — UNTOUCHED TEST SET (2025 H2 - 2026)
========================================================================
Test Samples Evaluated:            47,854 station-hours
Mean Absolute Error (MAE):         13.39 µg/m³
Root Mean Squared Error (RMSE):    26.67 µg/m³
Coefficient of Determination (R²): 0.9079
Mean Absolute Percentage Error:    33.12%
CPCB AQI Category Accuracy:        83.20%
CPCB AQI Category Macro F1:        76.45%
========================================================================
```

### Station-Wise Generalization Summary
Performance remained strong and consistent across all Indian climatic regions:
- **Delhi NCR Stations (Anand Vihar, DTU, R K Puram, Ghaziabad):** $R^2 \approx 0.89 - 0.92$, $\text{MAE} \approx 16.2 - 21.4 \ \mu\text{g/m}^3$ (higher absolute concentrations during winter smog).
- **Peninsular South Stations (Bengaluru, Amaravati, Hyderabad, Tirumala):** $R^2 \approx 0.88 - 0.91$, $\text{MAE} \approx 6.8 - 9.4 \ \mu\text{g/m}^3$ (cleaner ambient baseline).
- **Western & Eastern Stations (Navi Mumbai, Varanasi, Lucknow):** $R^2 \approx 0.89 - 0.92$, $\text{MAE} \approx 11.5 - 14.2 \ \mu\text{g/m}^3$.

---

## 6. Model Explainability & Physical Verification

Permutation feature importance analysis revealed physical consistency:
1. **Short-Term Temporal Persistence ($>65\%$ weight):** `lag_1h` is the dominant predictor, confirming that atmospheric aerosol inertia over 60-minute windows provides strong baseline guidance.
2. **Atmospheric Physics Modulation:**
   - **Atmospheric Ventilation Index ($V = WS \times PBL$):** Strongest environmental predictor. Captures atmospheric dispersion capacity; low ventilation values ($V < 2,000 \ \text{m}^2/\text{s}$) correctly trigger high concentration predictions.
   - **Planetary Boundary Layer Height (`PBL_Height`):** Key driver of vertical mixing depth.
   - **Surface Wind Speed (`Wind_Speed`):** Driver of horizontal advection and flushing.
3. **Diurnal and Seasonal Cycles:** Harmonic `sin_hour`, `cos_hour`, `sin_month`, and ambient `Temperature` provide diurnal boundary layer expansion signals.
4. **Geographic Priors:** `population_density_2025` and `elevation_m` establish localized baseline emission intensity.

---

## 7. Artifacts & Saved Model Inventory

All models, preprocessing transformers, and configurations are persisted in [models/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/):

| File Name | Size | Type | Description |
| :--- | :---: | :---: | :--- |
| [champion_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/champion_pm25_hgb.joblib) | 584 KB | Model | Champion HistGradientBoosting model for PM2.5 next-hour forecasting ($R^2 = 0.908$). |
| [xgboost_pm25.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/xgboost_pm25.joblib) | 1.2 MB | Model | XGBoost regressor for PM2.5 next-hour forecasting ($R^2 = 0.749$). |
| [pm10_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/pm10_hgb.joblib) | 584 KB | Model | HistGradientBoosting model for PM10 next-hour forecasting ($R^2 = 0.697$). |
| [pm25_lead6h_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/pm25_lead6h_hgb.joblib) | 584 KB | Model | HistGradientBoosting model for PM2.5 6-hour ahead forecasting ($R^2 = 0.593$). |
| [ridge_baseline.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/ridge_baseline.joblib) | 1 KB | Model | Regularized linear baseline model ($\alpha = 10.0$). |
| [imputer.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/imputer.joblib) | 1 KB | Transformer | Median feature imputer fitted strictly on training data. |
| [scaler.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/scaler.joblib) | 1.4 KB | Transformer | StandardScaler fitted strictly on training data. |
| [feature_names.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/feature_names.json) | 577 B | Config | Ordered list of 32 input feature names required for inference. |
| [evaluation_summary.json](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/evaluation_summary.json) | 2.3 KB | Metrics | Complete JSON log of all validation and test set evaluation metrics. |

---

## 8. Executable Notebooks Delivered (Phase 5)

All Phase 5 notebooks are created, executed, and saved in [notebooks/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/) with embedded outputs, data previews, and high-resolution charts:
1. [15_phase5_exploratory_analysis.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/15_phase5_exploratory_analysis.ipynb): Distributions of 7 pollutants, diurnal rush-hour cycles, and correlation analysis.
2. [16_phase5_baseline_models.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/16_phase5_baseline_models.ipynb): Persistence, 24h seasonal naive, OLS linear regression, and Ridge benchmarks.
3. [17_phase5_advanced_ml_models.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/17_phase5_advanced_ml_models.ipynb): Random Forest, HistGradientBoosting, XGBoost, PM10 next-hour, and PM2.5 6-hour models.
4. [18_phase5_model_evaluation.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/18_phase5_model_evaluation.ipynb): Final test set evaluation ($R^2 = 0.908$), AQI category classification ($83.2\%$), actual vs predicted plots, and residual analysis.
5. [19_phase5_model_explainability.ipynb](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/notebooks/19_phase5_model_explainability.ipynb): Permutation feature importances, atmospheric physics contribution, and ventilation index impact.

---

## 9. Remaining Limitations & Next Steps

### Remaining Limitations
1. **Geographic Coverage Scope:** Continuous hourly ground-truth modeling is evaluated on 13 benchmark monitoring stations across India. Model predictions for unmonitored rural grid cells must rely on satellite AOD and reanalysis meteorology without direct ground sensor feedback.
2. **Forecast Horizon:** Predictive utility remains strong up to 6 hours ($R^2 \approx 0.593$), but extends with decaying accuracy beyond 12 to 24 hours without operational NWP weather forecasts.

### Next Development Step
1. **Model Serving Pipeline:** Create a lightweight inference function (`src/models/predict.py`) that loads `champion_pm25_hgb.joblib` and executes real-time 1-hour and 6-hour forecasts from live sensor feeds.
2. **Spatial Grid Generalization:** Apply the trained model to Dataset B ([spatial_grid_daily_features.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/spatial_grid_daily_features.parquet)) to generate India-wide 26,001-grid spatial AQI surface maps.
