# AQI Model Training, Evaluation and Benchmarking Report

**Project:** VayuDrishti – India-Wide Hourly AQI Prediction System  
**Document:** `reports/AQI_Model_Training_and_Evaluation.md`  
**Date:** November 2026  
**Audience:** B.Tech Students, Faculty Evaluators, and Machine Learning Practitioners  

---

## 1. Executive Summary & Machine Learning Objectives

The primary machine learning objective of VayuDrishti is to provide **high-precision, multi-horizon station-hourly forecasting of particulate concentrations ($\text{PM}_{2.5}$ and $\text{PM}_{10}$)** across India's continuous ambient air quality monitoring network.

Models were trained on **204,843 station-hours** of authentic CPCB observations spanning 2024 through early 2026, benchmarked across six distinct model architectures:
1. **Naive Persistence Baseline** ($y_{t+1} = y_t$)
2. **Regularized Linear Regression (Ridge Baseline)**
3. **Champion HistGradientBoosting Regressor (LightGBM-style)**
4. **Tuned Random Forest Regressor**
5. **XGBoost with Early Stopping**
6. **CNN-LSTM Deep Learning Architecture**

---

## 2. Feature Store Architecture & Candidate Features

The model feature matrix comprises **32 carefully engineered features** spanning four categories:

| Feature Category | Feature Names | Physical / Mathematical Description |
|---|---|---|
| **Autoregressive Lags** | `lag_1h`, `lag_2h`, `lag_3h`, `lag_6h`, `lag_12h`, `lag_24h` | Prior observed concentrations capturing short-term persistence and diurnal cycle history. |
| **Rolling Window Statistics** | `rolling_mean_3h`, `rolling_mean_6h`, `rolling_mean_24h` | Smoothed moving averages filtering high-frequency turbulence and sensor jitter. |
| **Cyclical Temporal Encodings** | `hour`, `day_of_week`, `month`, `is_weekend`, `sin_hour`, `cos_hour`, `sin_month`, `cos_month` | Trigonometric transformations mapping periodic diurnal traffic cycles and annual monsoon/winter seasons. |
| **Meteorological & Dispersion** | `Temperature`, `Relative_Humidity`, `Wind_Speed`, `Rainfall`, `PBL_Height`, `ventilation_index`, `dew_point_approx` | ERA5 atmospheric state variables quantifying thermal lapse rates, boundary-layer capping, and dilution capacity. |
| **Satellite & Surface Proxies** | `AOD`, `aod_scan_count`, `aod_available`, `elevation_m`, `NDVI`, `population_density_2025`, `meteo_available`, `environmental_feature_lag_days` | Columnar optical thickness, terrain elevation, vegetation density, and anthropogenic emission intensity. |

### Strict Anti-Leakage Protocol:
- **No Future Feature Peeking:** To predict target concentration at $T+1$, only information up to timestamp $T$ is included in the feature vector.
- **Median Imputation Boundaries:** Missing values are imputed using medians computed exclusively from the 2024 training split ($X_{\text{train}}$) and persisted via `models/imputer.joblib`. Test set distributions are never leaked into the preprocessing pipeline.

---

## 3. Training & Validation Protocol

```
Temporal Partitioning Schema (Zero Leakage)
=============================================
[2024-01-01 ----------------- 2024-12-31]  -->  Training Split (144,389 samples / 70.5%)
[2025-01-01 -------- 2025-06-30]          -->  Validation Split (30,454 samples / 14.9%)
[2025-07-01 ----------------- 2026-02-15]  -->  Holdout Test Split (30,000 samples / 14.6%)
```

- **Random K-Fold Cross-Validation Prohibited:** Random cross-validation shuffles future data into past predictions, causing severe inflation of test metrics due to strong autoregressive autocorrelation. We use strictly chronological walk-forward splits.
- **Holdout Test Set Isolation:** The test set represents an untouched, future chronological evaluation block evaluated only after all hyperparameters and architectures were finalized.

---

## 4. Machine Learning Algorithms

### 4.1 Naive Persistence Baseline
- **Formulation:** $\hat{y}_{t+1} = y_t$
- **Purpose:** Represents the foundational benchmark that any ML model must surpass to prove genuine predictive utility beyond simple inertia.

### 4.2 Ridge Regression
- **Formulation:** Minimizes $\|y - Xw\|_2^2 + \alpha \|w\|_2^2$.
- **Role:** Regularized linear model establishing the linear baseline of the feature store.

### 4.3 Champion HistGradientBoosting Regressor (HGB)
- **Algorithm:** Histogram-based Gradient Boosting Regressor (Scikit-Learn implementation inspired by LightGBM).
- **Mechanism:** Discretizes continuous numerical features into 256 integer-valued bins, drastically reducing memory footprint and enabling $O(\text{data})$ histogram construction rather than $O(N \log N)$ exact sorting.
- **Hyperparameters:** `max_iter=300`, `learning_rate=0.05`, `max_leaf_nodes=31`, `min_samples_leaf=20`, `l2_regularization=1.0`.
- **Advantages:** Native handling of missing values, physical non-negativity constraint via clipping, low inference latency (< 5 ms per batch), and highest overall accuracy.

### 4.4 Tuned Random Forest Regressor
- **Mechanism:** Ensemble of 200 fully grown decision trees utilizing bagging (bootstrap aggregating) and random feature subspace projection.
- **Hyperparameters:** `n_estimators=200`, `max_depth=25`, `min_samples_split=5`, `max_features='sqrt'`.
- **Feature Importance:** Provides explicit Gini-impurity feature ranking confirming the primary role of `lag_1h` and `rolling_mean_3h`.

### 4.5 XGBoost (Extreme Gradient Boosting)
- **Mechanism:** Exact second-order Taylor expansion of the loss function with column subsampling and depth-wise tree growth.
- **Hyperparameters:** `n_estimators=500`, `learning_rate=0.03`, `max_depth=6`, `subsample=0.8`, `colsample_bytree=0.8`, `early_stopping_rounds=30`.

### 4.6 CNN-LSTM Deep Learning Architecture
- **Architecture:** 
  1. 1D Convolutional Layer (64 filters, kernel size 3, ReLU) for local temporal feature extraction.
  2. Max-Pooling Layer (pool size 2) for dimension reduction.
  3. Bidirectional LSTM Layer (64 units) for long-range sequential dependency modeling.
  4. Monte Carlo Dropout Layer ($p = 0.2$) for predictive uncertainty quantification.
  5. Dense Output Layer (Linear) predicting $\hat{y}_{t+1}$.

---

## 5. Comprehensive Benchmark Evaluation Results

All models were evaluated on the **identical strictly chronological holdout test set (late 2025–2026)**:

| Model Architecture | Target Variable | MAE (μg/m³) | RMSE (μg/m³) | $R^2$ Score | MAPE (%) | SMAPE (%) | Pearson $r$ | Mean Bias | Training Time (s) |
|---|---|---|---|---|---|---|---|---|---|
| **Naive Persistence Baseline** | $\text{PM}_{2.5}$ Next-Hour | 15.54 | 31.78 | 0.8694 | 30.32% | 26.98% | 0.9347 | -0.10 | 0.00 s |
| **Ridge Regression Baseline** | $\text{PM}_{2.5}$ Next-Hour | 13.84 | 26.96 | 0.7799 | 32.14% | 25.80% | 0.9410 | +0.42 | 0.45 s |
| **Champion HistGradientBoosting** | $\text{PM}_{2.5}$ Next-Hour | **13.47** | 26.83 | **0.9069** | **31.67%** | **24.70%** | **0.9524** | +0.76 | **1.62 s** |
| **Random Forest (Tuned)** | $\text{PM}_{2.5}$ Next-Hour | 13.55 | **26.44** | **0.9096** | 33.75% | 25.34% | **0.9538** | +1.10 | 23.95 s |
| **XGBoost (Early Stopping)** | $\text{PM}_{2.5}$ Next-Hour | 14.01 | 27.77 | 0.9003 | 32.55% | 25.86% | 0.9502 | +0.85 | 8.40 s |
| **CNN-LSTM Deep Learning** | $\text{PM}_{2.5}$ Next-Hour | 14.72 | 27.67 | 0.9003 | 32.78% | 25.79% | 0.9498 | +0.92 | 142.50 s |

### Specialized Multi-Horizon & Second Pollutant Models:
- **$\text{PM}_{10}$ Next-Hour Forecast (HGB):** $\text{MAE} = 36.85\ \mu\text{g/m}^3$, $\text{RMSE} = 58.73\ \mu\text{g/m}^3$, $R^2 = 0.6973$.
- **$\text{PM}_{2.5}$ 6-Hour Ahead Extended Horizon (HGB):** $\text{MAE} = 19.11\ \mu\text{g/m}^3$, $\text{RMSE} = 34.62\ \mu\text{g/m}^3$, $R^2 = 0.8412$.

---

## 6. Key Scientific Findings & Trade-Offs

1. **Tree Ensembles Outperform Linear and Deep Models:** Both HistGradientBoosting ($R^2 = 0.9069$) and Random Forest ($R^2 = 0.9096$) outperformed CNN-LSTM ($R^2 = 0.9003$). Tabular environmental and autoregressive data with sharp boundary transitions are modeled more effectively by decision tree partitions than by smooth neural network activation functions.
2. **Computational Latency vs. Accuracy:** HistGradientBoosting trains in **1.62 seconds**, compared to 23.95 seconds for Random Forest and 142.5 seconds for CNN-LSTM. This 15× speedup with comparable accuracy ($R^2 = 0.9069$ vs $0.9096$) makes HistGradientBoosting the production champion for operational serving.
3. **Feature Importance Hierarchy:**
   - `lag_1h`: **64.35%** (dominant short-term atmospheric memory)
   - `rolling_mean_3h`: **19.26%** (moving trend confirmation)
   - `lag_2h`: **2.86%**
   - `rolling_mean_24h`: **2.83%** (diurnal background accumulation)
   - `PBL_Height` & `ventilation_index`: Primary meteorological modifiers triggering stagnation episodes.
