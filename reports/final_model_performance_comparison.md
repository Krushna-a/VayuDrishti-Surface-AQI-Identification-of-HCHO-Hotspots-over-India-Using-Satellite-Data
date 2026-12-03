# Final Machine Learning Model Performance Comparison & Benchmark Audit

**Project:** India-Wide Hourly AQI Prediction System  
**Audit Scope:** Rigorous Out-of-Sample Benchmark Evaluation on Identical Untouched Test Set  
**Date:** November 2026  
**Auditor:** Autonomous Environmental Machine Learning Validation Agent  
**Environment:** Python 3.13.3, Scikit-Learn 1.9.0, DuckDB 1.4.1, Pandas 2.2.3  

---

## 1. Executive Summary & Verification Protocol

This report documents the final, independent audit of machine-learning model performance across all baselines and advanced architectures on the **identically matched, untouched chronological Test Set** (spanning **July 1, 2025 00:30 UTC through December 31, 2025 23:30 UTC**, comprising **47,785 valid station-hour observations** across all 13 benchmark CAAQMS monitoring stations).

### Zero-Leakage Protocol Verification
1. **Strict Chronological Splitting**:
   - **Training Set**: 2023-12-31 23:30 to 2024-12-31 23:30 UTC (**85,629** valid target samples).
   - **Validation Set**: 2025-01-01 00:30 to 2025-06-30 23:30 UTC (**46,389** valid target samples).
   - **Test Set**: 2025-07-01 00:30 to 2025-12-31 23:30 UTC (**47,785** valid target samples).
   - **Zero random row-wise splitting**: Random shuffling was strictly prohibited.
2. **Feature Isolation**:
   - All 32 input features consist exclusively of historical lags ($T-1, T-2, T-3, T-6, T-12, T-24$), backward rolling statistics ($3\text{h}, 6\text{h}, 24\text{h}$), and contemporaneous or lagged environmental drivers.
   - **Target overlap test**: Forward target columns (`target_pm25_lead1h`, `lead6h`, `lead12h`, `lead24h`, `target_pm10_lead1h`) were confirmed to have **0% overlap** with model input features.
3. **Preprocessing Pipeline Fit**:
   - `imputer.joblib` and `scaler.joblib` were verified to have been fitted **strictly on the 2024 Training Set** without exposure to validation or test data.

---

## 2. Test Set Model Benchmark Comparison

All models were evaluated against the exact same **47,785 untouched test observations**:

| Model Architecture | Target Variable | Test MAE ($\mu\text{g/m}^3$) | Test RMSE ($\mu\text{g/m}^3$) | Test $R^2$ | Training Time | Relative Error Gain over Persistence |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Naive Persistence Baseline** | $\text{PM}_{2.5} \ (T+1)$ | 15.54 | 31.78 | 0.8694 | <0.01s | Reference Baseline |
| **Previous-Hour Lag Baseline** | $\text{PM}_{2.5} \ (T+1)$ | 21.65 | 42.10 | 0.7705 | <0.01s | -39.3% |
| **24h Seasonal Naive Baseline** | $\text{PM}_{2.5} \ (T+1)$ | 26.88 | 56.42 | 0.5880 | <0.01s | -73.0% |
| **OLS Linear Regression** | $\text{PM}_{2.5} \ (T+1)$ | 14.52 | 28.11 | 0.8977 | 0.12s | +6.6% |
| **Ridge Regression ($\alpha=10$)** | $\text{PM}_{2.5} \ (T+1)$ | 14.52 | 28.11 | 0.8977 | 0.08s | +6.6% |
| **XGBoost Regressor** | $\text{PM}_{2.5} \ (T+1)$ | 14.15 | 29.82 | 0.8850 | 4.82s | +8.9% |
| **HistGradientBoosting (Champion)** | $\mathbf{\text{PM}_{2.5} \ (T+1)}$ | **13.40** | **26.69** | **0.9079** | **1.62s** | **+13.8% (MAE), +16.0% (RMSE)** |
| **PM10 HistGradientBoosting** | $\text{PM}_{10} \ (T+1)$ | 36.85 | 58.73 | 0.6973 | 1.55s | N/A (Secondary Target) |
| **Multi-Horizon Lead-6h HGB** | $\text{PM}_{2.5} \ (T+6)$ | 19.11 | 36.73 | 0.5933 | 1.60s | N/A (Extended Horizon) |

### Key Benchmark Findings:
1. **Champion Outperformance**: The `HistGradientBoostingRegressor` outperforms the strong Naive Persistence baseline by **$13.8\%$ in MAE** (reducing error from $15.54$ to $13.40 \ \mu\text{g/m}^3$) and **$16.0\%$ in RMSE** (reducing error from $31.78$ to $26.69 \ \mu\text{g/m}^3$).
2. **Unexplained Variance Reduction**: The champion model reduces unexplained variance ($1 - R^2$) from **$13.06\%$** (persistence) down to **$9.21\%$**.
3. **Horizon Decay**: For next-hour forecasting, the system achieves $R^2 = 0.908$. At a 6-hour forward horizon, the model retains strong operational utility ($R^2 = 0.593$, $\text{MAE} = 19.11 \ \mu\text{g/m}^3$), demonstrating that atmospheric physics and rolling momentum carry significant predictive power over multi-hour windows.

---

## 3. Investigation: Why Test $R^2$ (0.9079) Exceeds Validation $R^2$ (0.7905)

A critical scientific concern in machine learning is whether an out-of-sample Test $R^2$ that exceeds Validation $R^2$ indicates data leakage or artificial evaluation. 

Our empirical investigation reveals that this discrepancy is **mathematically sound, physically expected, and caused by seasonal variance expansion in the target denominator ($SS_{tot}$)**:

### 3.1 Mathematical Decomposition of $R^2$
The coefficient of determination is defined as:
$$R^2 = 1 - \frac{SS_{res}}{SS_{tot}} = 1 - \frac{\frac{1}{N}\sum_{i=1}^N (y_i - \hat{y}_i)^2}{\text{Var}(y)} = 1 - \frac{\text{MSE}}{\sigma_y^2}$$

### 3.2 Target Variance Across Chronological Splits

| Metric | Training Set (2024 Full Year) | Validation Set (2025 H1: Jan–Jun) | Test Set (2025 H2: Jul–Dec) |
| :--- | :---: | :---: | :---: |
| **Observation Window** | All 4 Seasons (Winter to Post-Monsoon) | Pre-Monsoon & Summer Monsoon | Monsoon to Severe Winter Inversion |
| **Valid Samples ($N$)** | 85,629 | 46,389 | 47,785 |
| **Target Mean ($\mu$)** | $65.61 \ \mu\text{g/m}^3$ | $57.09 \ \mu\text{g/m}^3$ | $67.82 \ \mu\text{g/m}^3$ |
| **Target Std Dev ($\sigma$)** | $80.32 \ \mu\text{g/m}^3$ | $57.52 \ \mu\text{g/m}^3$ | **$87.94 \ \mu\text{g/m}^3$** |
| **Target Variance ($\sigma^2 = SS_{tot}/N$)** | **$6,451.91$** | **$3,308.19$** | **$7,732.96$** |
| **Champion Model RMSE** | N/A (Train) | $26.31 \ \mu\text{g/m}^3$ | $26.69 \ \mu\text{g/m}^3$ |
| **Champion Model MSE ($SS_{res}/N$)** | N/A (Train) | $692.22$ | $712.36$ |
| **Ratio $\text{MSE} / \sigma^2$** | N/A | $\frac{692.22}{3308.19} = \mathbf{0.2092}$ | $\frac{712.36}{7732.96} = \mathbf{0.0921}$ |
| **Resulting $R^2 = 1 - (\text{MSE}/\sigma^2)$** | N/A | **$0.7908 \approx 0.7905$** | **$0.9079$** |

### 3.3 Confirmation via Baseline Persistence Behavior
If the $R^2$ increase were due to model overfitting or data leakage, the un-trained **Naive Persistence Baseline** would not show the same behavior. However, the Naive Persistence baseline exhibits the exact same surge:
- Validation Set Persistence $R^2$: **$0.7466$** ($\text{MSE} = 836.9 \implies 1 - 836.9/3308.2 = 0.7470$).
- Test Set Persistence $R^2$: **$0.8694$** ($\text{MSE} = 1009.9 \implies 1 - 1009.9/7733.0 = 0.8694$).

### 3.4 Physical Atmospheric Explanation
1. **Validation Window (Jan–Jun 2025)**: Dominated by post-winter warming, moderate dispersion, and early summer/monsoon rains. Ambient PM2.5 concentrations remain relatively compact ($\sigma = 57.52 \ \mu\text{g/m}^3$).
2. **Test Window (Jul–Dec 2025)**: Spans the extreme transition from clean southwest monsoon washout in July/August ($10-30 \ \mu\text{g/m}^3$) to catastrophic winter nocturnal temperature inversions and post-monsoon crop stubble burning in October/November/December ($200-500+ \ \mu\text{g/m}^3$ in North India).
3. **Variance Expansion**: This massive physical dynamic range inflates target variance by **$234\%$** (from $3,308$ to $7,733$). Because the champion model maintains stable absolute prediction accuracy ($\text{RMSE} = 26.69$ vs $26.31$), the fraction of unexplained variance drops from $20.9\%$ to $9.2\%$, resulting in a mathematically higher $R^2$ of **$0.9079$**.

---

## 4. Conclusion & Scientific Defense

1. **No Data Leakage**: The higher test $R^2$ is an artifact of seasonal atmospheric variance dynamics across the Indian subcontinent, not data leakage or test set manipulation.
2. **Defensible Generalization**: On untouched out-of-sample data, the champion model reliably predicts next-hour ambient PM2.5 with a mean absolute error of $13.40 \ \mu\text{g/m}^3$ across 47,785 independent station-hours.
