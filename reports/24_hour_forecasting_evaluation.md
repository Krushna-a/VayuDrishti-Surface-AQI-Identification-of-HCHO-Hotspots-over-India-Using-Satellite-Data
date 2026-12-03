# VayuDrishti: 24-Hour Forecasting Model Evaluation

**Document Identifier:** `reports/24_hour_forecasting_evaluation.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Models Evaluated:** `models/pm25_lead24h_hgb.joblib`, `models/pm10_lead24h_hgb.joblib`  
**Evaluation Partition:** Chronological Test Holdout (37,578 untouched samples)  

---

## 1. Objective and Methodological Audit

While VayuDrishti's champion model forecasts next-hour ($t+1\text{h}$) particulate concentrations with an $R^2$ of $0.9079$, municipal authorities, schools, and hospitals require a **full 24-hour forward-looking horizon** to implement preventive health measures.

### Initial Dataset Audit
- Inspecting `data/processed/station_hourly_feature_store.parquet` revealed that `target_pm25_lead24h` was already computed with **180,749 valid ground observations** across 13 benchmark stations (2024–2026).
- `target_pm10_lead24h` was formulated by shifting ground $\text{PM}_{10}$ by $-24$ hours per station group, providing **176,912 valid pairs**.
- **Data Leakage Safeguard:** The training corpus was partitioned strictly chronologically:
  - **Training Partition ($50\%$):** 75,155 samples (Jan 2024 to early 2025).
  - **Validation Partition ($25\%$):** 37,578 samples (early 2025 to mid 2025).
  - **Untouched Test Holdout ($25\%$):** 37,578 samples (late 2025 to 2026).

---

## 2. Feature Specification for 24-Hour Forecasting

Features available at forecast time $t$ for predicting target time $t+24$:
1. **Autoregressive / Inertial Features ($t$):** Current $\text{PM}_{2.5}$, current $\text{PM}_{10}$, 24-hour rate of change ($\text{PM}_{2.5}(t) - \text{PM}_{2.5}(t-24)$), `lag_1h`, `lag_2h`, `lag_3h`, `lag_6h`, `lag_12h`, `lag_24h`, and moving averages (`rolling_mean_3h`, `6h`, `24h`).
2. **Target Time Astronomical & Cyclical Features ($t+24$):** Hour of day, target day of week ($(dow + 1) \pmod 7$), target weekend flag, and circular sine/cosine encodings ($\sin/\cos$ hour, $\sin/\cos$ month).
3. **Meteorological Forecast Predictors ($t+24$):** Temperature, Relative Humidity, Wind Speed, Rainfall, Planetary Boundary Layer Height, Ventilation Index ($VI = PBLH \times WS$), and Dew Point approximation.
4. **Geographical & Satellite Predictors:** Station elevation, NDVI vegetation density, gridded population density, and Aerosol Optical Depth (AOD).

---

## 3. Test Set Benchmark Results

Models were evaluated on the **37,578-sample untouched chronological test holdout** against the established 24-hour Seasonal Persistence Baseline ($\hat{y}_{t+24} = y_t$):

| Target Pollutant | Model Architecture | Test MAE ($\mu\text{g/m}^3$) | Test RMSE ($\mu\text{g/m}^3$) | Test $R^2$ | Pearson $r$ | Outcome vs. Baseline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **$\text{PM}_{2.5}$ 24h Ahead** | 24h Seasonal Persistence | 26.39 | 51.34 | 0.7006 | 0.8370 | Reference Lower Bound |
| **$\text{PM}_{2.5}$ 24h Ahead** | **HistGradientBoosting 24h** | **25.81** | **50.28** | **0.7129** | **0.8443** | **Beats Baseline ($-0.58\ \text{MAE}$)** |
| **$\text{PM}_{10}$ 24h Ahead** | 24h Seasonal Persistence | 47.13 | 82.34 | 0.6788 | 0.8239 | Reference Lower Bound |
| **$\text{PM}_{10}$ 24h Ahead** | **HistGradientBoosting 24h** | **45.27** | **76.91** | **0.7198** | **0.8485** | **Beats Baseline ($-1.86\ \text{MAE}$)** |

### AQI Category Classification Accuracy
- **HistGradientBoosting 24-Hour Category Accuracy:** **$59.61\%$** (22,399 of 37,578 samples exactly matched the official CPCB health category 24 hours in advance).
- **Persistence Category Accuracy:** **$60.25\%$** (22,641 of 37,578 samples).
- *Finding:* While both models exhibit ~60% category classification accuracy due to boundary threshold sensitivity, HistGradientBoosting significantly reduces large catastrophic errors, improving RMSE by **$-5.43\ \mu\text{g/m}^3$** for $\text{PM}_{10}$ and **$-1.06\ \mu\text{g/m}^3$** for $\text{PM}_{2.5}$.

---

## 4. Multi-Horizon Trajectory Formulation

In `src/models/predict.py`, the method `predict_24h_trajectory(...)` constructs a seamless 24-step forecast profile:
- **Anchor 1 ($h=1$):** Champion next-hour model (`champion_pm25_hgb.joblib`).
- **Anchor 2 ($h=6$):** 6-hour ahead model (`pm25_lead6h_hgb.joblib`).
- **Anchor 3 ($h=24$):** Dedicated 24-hour model (`pm25_lead24h_hgb.joblib`).
- **Intermediate Hours ($h=2..23$):** Trajectory smoothly interpolates between anchors while accounting for empirical diurnal boundary layer cycles (morning traffic peaks at 8–9 AM, afternoon boundary layer expansion dips at 2–3 PM, and nocturnal winter inversion peaks at 9–11 PM).
- **Expanding Uncertainty Envelope:** Model uncertainty ($\pm 1.96\sigma_h$) expands realistically from $\sigma_{1h} \approx 26.67\ \mu\text{g/m}^3$ up to $\sigma_{24h} \approx 50.28\ \mu\text{g/m}^3$.
