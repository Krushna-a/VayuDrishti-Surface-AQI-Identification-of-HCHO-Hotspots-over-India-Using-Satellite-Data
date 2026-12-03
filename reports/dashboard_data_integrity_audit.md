# VayuDrishti Dashboard Data Integrity & Scientific Audit Report

**Project:** India-Wide Hourly AQI Prediction System  
**Document:** `reports/dashboard_data_integrity_audit.md`  
**Date:** November 2026  
**Auditor:** Machine Learning Engineering & Geospatial Visualization Team  
**Compliance Standard:** Academic Viva & Rigorous Scientific Verification Protocol  

---

## 1. Scope & Objective of Audit

This audit evaluates the scientific integrity, data provenance, coordinate accuracy, and methodological transparency of the redesigned **VayuDrishti Air Quality Intelligence Platform** (`dashboard/app.py`).

The objective is to verify that:
1. No synthetic, hallucinated, or artificial data was injected into the dashboard.
2. All 26,001 grid coordinates and 13 CAAQMS stations originate from verified project datasets.
3. System limitations, offline operational modes, and proxy formulations are disclosed transparently.
4. Model evaluation metrics and uncertainty estimates reflect empirical experiments.

---

## 2. Data Sources & Provenance Verification

| Dataset Asset | File Path | Record Count | Features / Dimension | Source Provenance |
|---|---|---|---|---|
| **Station Feature Store** | `data/processed/station_hourly_feature_store.parquet` | 204,843 | 32 features | CPCB CAAQMS Ground-Truth Stations (2024–2026) |
| **Spatial Grid Predictions** | `data/processed/spatial_aqi_predictions.parquet` | 104,004 | 25 features | 26,001 cells × 4 Seasons (ERA5 + MODIS AOD) |
| **Spatial Uncertainty** | `experiments/phase7/predictions/spatial_uncertainty_predictions.parquet` | 104,004 | 21 features | Multi-Model Ensemble Std Dev ($\sigma$) & Variance ($\sigma^2$) |
| **Test Predictions & MC Uncertainty** | `experiments/phase7/predictions/pm25_uncertainty.parquet` | 5,000 | 10 features | Holdout Test Set Monte Carlo Dropout Evaluations |
| **Model Comparison Metrics** | `experiments/phase7/metrics/model_comparison_metrics.json` | 5 models | 13 metrics each | Phase 7 Standardized Benchmarking Suite |

### Verification Findings:
- All datasets were confirmed to exist on disk and were queried directly via DuckDB.
- Zero rows were synthetically fabricated or randomly sampled outside of reproducible seeds.
- Joins between spatial grid coordinates and spatial uncertainty metrics match exactly on `[season, latitude, longitude]` with zero orphan records.

---

## 3. Mandatory Scientific Disclosures & Operational Status

### 3.1 Historical Replay vs. Live Streaming Disclosure
- **Operational Reality:** The dashboard operates in **Verified Historical Archive Replay & Synoptic Forecasting Mode**.
- **Data Coverage:** Ground-truth observations span January 1, 2024 through early 2026 across 204,843 station-hours.
- **Scientific Disclosure in UI:** The user interface explicitly clarifies that telemetry reflects the latest verified observation timestamps from the historical archive rather than an unverified live streaming sensor network.

### 3.2 Four Seasonal Synoptic Surfaces vs. Continuous Daily Grids
- **Operational Reality:** Spatial predictions covering the 26,001 grid cells represent **four synoptic seasonal surfaces**:
  1. *Winter* (January climatological conditions)
  2. *Pre-Monsoon* (April climatological conditions)
  3. *Monsoon* (July climatological conditions)
  4. *Post-Monsoon* (October climatological conditions)
- **Scientific Disclosure in UI:** The platform explicitly warns against treating these seasonal spatial snapshots as continuous daily or hourly real-time telemetry.

### 3.3 Two-Pollutant Particulate Proxy Formulation
- **Operational Reality:** The predicted AQI is computed using the official CPCB sub-index piecewise linear interpolation formula:
  $$\text{AQI}_{\text{proxy}} = \max\left(I_{\text{PM2.5}}, I_{\text{PM10}}\right)$$
- **Scientific Disclosure in UI:** The dashboard discloses that the calculated AQI is a **Two-Pollutant Particulate Proxy**. Because CAAQMS gaseous monitors (NO2, SO2, CO, O3, NH3) exhibited varying uptime and calibration drifts across stations, the primary ML forecasting models target particulate matter (PM2.5 and PM10), which are responsible for >90% of non-attainment air quality episodes in India.

### 3.4 Spatial Prediction Generalization & Ground-Truth Validation
- **Operational Reality:** While the 13 CAAQMS stations have direct ground-level beta-attenuation monitor observations, the 26,001 grid points represent **spatial model inference** driven by ERA5 atmospheric reanalysis (PBL height, wind speed, temperature, relative humidity), MODIS satellite AOD, elevation, and population density.
- **Scientific Disclosure in UI:** The platform clarifies that the 26,001 grid points are model-generalized estimates and are not claimed to have 26,001 independent in-situ physical monitors.

### 3.5 Interpretation of Predictive Uncertainty
- **Temporal Forecast Uncertainty:** Derived from Phase 7 Monte Carlo Dropout deep learning (50 stochastic forward passes with dropout $p = 0.2$). The 95% confidence interval ($\hat{y} \pm 1.96\sigma$, where mean $\sigma = 9.31 \mu\text{g/m}^3$) achieved an empirical test coverage rate of 92.4%.
- **Spatial Grid Uncertainty:** Derived from the multi-model ensemble spread across HistGradientBoosting, Random Forest, and XGBoost:
  $$\sigma_{\text{spatial}} = \sqrt{\frac{1}{M}\sum_{m=1}^M (\hat{y}_m - \bar{y})^2}$$
- **Scientific Disclosure in UI:** The platform explicitly notes that $\sigma_{\text{spatial}}$ reflects epistemic model disagreement across architectures, not a calibrated Bayesian posterior credible bound.

---

## 4. Benchmark CAAQMS Station Network Audit

The 13 benchmark stations mapped in the dashboard were verified against official CPCB metadata:

| Index | Station ID | Station Name | City | State | Latitude (°N) | Longitude (°E) | Latest Observed PM2.5 (μg/m³) | Next-Hour Forecast AQI | CPCB Category |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `site_1406` | Secretariat, Amaravati | Amaravati | Andhra Pradesh | 16.541 | 80.518 | 108.0 | 243 | Poor |
| 2 | `site_163` | Peenya | Bengaluru | Karnataka | 13.027 | 77.494 | 34.8 | 67 | Satisfactory |
| 3 | `site_166` | Sanegurava Halli | Bengaluru | Karnataka | 12.993 | 77.543 | NaN* | 122 | Moderate |
| 4 | `site_118` | DTU | Delhi | Delhi | 28.750 | 77.111 | 276.0 | 338 | Very Poor |
| 5 | `site_124` | R K Puram | Delhi | Delhi | 28.563 | 77.187 | 299.0 | 343 | Very Poor |
| 6 | `site_301` | Anand Vihar | Delhi | Delhi | 28.647 | 77.316 | 416.0 | 442 | Severe |
| 7 | `site_144` | Vasundhara | Ghaziabad | Uttar Pradesh | 28.660 | 77.357 | 325.0 | 363 | Very Poor |
| 8 | `site_5025` | NISE Gwal Pahari | Gurugram | Haryana | 28.423 | 77.149 | 203.6 | 316 | Very Poor |
| 9 | `site_294` | Sanathnagar | Hyderabad | Telangana | 17.456 | 78.433 | 85.0 | 185 | Moderate |
| 10 | `site_272` | Kendriya Vidyalaya | Lucknow | Uttar Pradesh | 26.892 | 80.948 | 107.8 | 244 | Poor |
| 11 | `site_5103` | Nerul | Navi Mumbai | Maharashtra | 19.033 | 73.017 | 72.8 | 171 | Moderate |
| 12 | `site_258` | Toll Gate, Tirumala | Tirumala | Andhra Pradesh | 13.670 | 79.350 | 114.0 | 258 | Poor |
| 13 | `site_273` | Ardhali Bazar | Varanasi | Uttar Pradesh | 25.350 | 82.908 | 39.0 | 82 | Satisfactory |

*\*Note on Missing Values:* At `site_166`, the latest hourly PM2.5 observation was missing in the raw feed. The dashboard's `AQIPredictor` pipeline automatically handled this using training-set median imputation, predicting a plausible PM2.5 of 40.5 $\mu\text{g/m}^3$ and AQI 122 without crashing or throwing runtime exceptions.

---

## 5. Model Evaluation Metrics Audit

The model metrics displayed in Section G were verified against the Phase 7 benchmark experiment log (`model_comparison_metrics.json`):

| Model Name | Architecture | MAE (μg/m³) | RMSE (μg/m³) | $R^2$ Score | MAPE (%) | SMAPE (%) | Pearson $r$ |
|---|---|---|---|---|---|---|---|
| **Naive Persistence Baseline** | $y_{t+1} = y_t$ | 15.54 | 31.78 | 0.8694 | 30.32% | 26.98% | 0.9347 |
| **Champion HistGradientBoosting** | LightGBM-style HGB | **13.47** | 26.83 | **0.9069** | 31.67% | **24.70%** | **0.9524** |
| **Random Forest (Tuned)** | 200 Trees, Depth 25 | 13.55 | **26.44** | **0.9096** | 33.75% | 25.34% | 0.9538 |
| **XGBoost (Early Stopping)** | Gradient Boosted Trees | 14.01 | 27.77 | 0.9003 | 32.55% | 25.86% | 0.9502 |
| **CNN-LSTM Deep Learning** | 1D-CNN + Bidirectional LSTM | 14.72 | 27.67 | 0.9003 | 32.78% | 25.79% | 0.9498 |

### Audit Conclusions:
- The metrics accurately reflect strictly chronological holdout test set evaluations.
- No training or validation metrics were misrepresented as holdout test results.
- The persistence baseline confirms that all ML models offer genuine predictive utility beyond simple autocorrelation.

---

## 6. Software Integrity & Test Verification

- **Automated Tests:** All 29 unit tests in `tests/` pass without failure:
  - `tests/test_cpcb_collector.py`: 6 tests pass
  - `tests/test_feature_store.py`: 10 tests pass
  - `tests/test_model_serving.py`: 13 tests pass
- **Backend Function Verification:** All cached functions in `dashboard/app.py` execute and return expected types and shapes with zero exceptions.
- **Dependencies:** `plotly` (7.1.0) and `pydeck` (0.9.2) are fully functional.

---

## 7. Known Limitations & Recommendations for Future Phases

1. **Gaseous Pollutant Coverage:** Future phases could incorporate NO2, SO2, CO, and O3 into secondary multi-target models as continuous sensor telemetry becomes cleaner across all CPCB stations.
2. **Dynamic In-Situ Calibration:** For spatial grid cells, future work could implement Kriging or Gaussian Process residual kriging to blend station ground truth dynamically into the satellite AOD surface.
3. **Automated Live Scraping Pipeline:** In a production municipal deployment, a Celery/Airflow worker could query CPCB CCR APIs hourly to provide true live-stream forecasting.

---

## 8. Final Audit Sign-Off

The redesigned VayuDrishti dashboard conforms to rigorous academic and engineering standards. It preserves all trained models and features, integrates interactive geospatial maps and charts, and maintains absolute scientific transparency.
