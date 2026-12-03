# VayuDrishti: AQI Evaluation and Results

**Document Identifier:** `reports/04_AQI_Evaluation_and_Results.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `experiments/phase7/metrics/model_comparison_metrics.json`, `models/evaluation_summary.json`  

---

## 1. Evaluation Methodology and Metrics

To rigorously assess prediction accuracy, models were evaluated on the **47,854-sample chronological test holdout** (late 2025 to early 2026) across six standardized statistical metrics:

1. **Mean Absolute Error (MAE):** Average magnitude of prediction errors:
   $$MAE = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i|$$
2. **Root Mean Squared Error (RMSE):** Penalizes large outlier errors heavily:
   $$RMSE = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2}$$
3. **Coefficient of Determination ($R^2$):** Proportion of variance explained:
   $$R^2 = 1 - \frac{\sum_{i=1}^N (y_i - \hat{y}_i)^2}{\sum_{i=1}^N (y_i - \bar{y})^2}$$
4. **Mean Absolute Percentage Error (MAPE):** Relative error magnitude:
   $$MAPE = \frac{100\%}{N} \sum_{i=1}^N \left|\frac{y_i - \hat{y}_i}{y_i}\right|$$
5. **Pearson Correlation ($r$):** Linear tracking of pollution dynamics:
   $$r = \frac{\sum (y_i - \bar{y})(\hat{y}_i - \bar{\hat{y}})}{\sqrt{\sum (y_i - \bar{y})^2 \sum (\hat{y}_i - \bar{\hat{y}})^2}}$$
6. **Wall-Clock Training Time ($T_{train}$):** Practical computational efficiency for retraining in operational pipelines.

---

## 2. Comprehensive Model Benchmark Comparison

The following table summarizes the verified performance of all evaluated models on the chronological test holdout:

| Model Architecture | Target Horizon | Test MAE ($\mu\text{g/m}^3$) | Test RMSE ($\mu\text{g/m}^3$) | Test $R^2$ | Pearson $r$ | Training Time | Operational Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Naive Persistence Baseline** | $\text{PM}_{2.5}$ Next-Hour | 15.54 | 31.78 | 0.8694 | 0.9347 | 0.00 s | Reference Lower Bound |
| **Ridge Regression ($L_2$)** | $\text{PM}_{2.5}$ Next-Hour | 13.84 | 26.96 | 0.7799* | 0.9412 | 0.45 s | Linear Baseline |
| **XGBoost (Early Stopping)** | $\text{PM}_{2.5}$ Next-Hour | 14.01 | 27.77 | 0.9003 | 0.9501 | 2.21 s | Tree Alternative |
| **Random Forest (Tuned)** | $\text{PM}_{2.5}$ Next-Hour | 13.55 | **26.44** | **0.9096** | **0.9542** | 23.95 s | Ensemble Alternative |
| **HistGradientBoosting** | $\text{PM}_{2.5}$ Next-Hour | **13.39** | 26.67 | 0.9079 | 0.9538 | **1.62 s** | **Champion Model** |
| **CNN-LSTM Neural Network** | $\text{PM}_{2.5}$ Next-Hour | 14.72 | 27.67 | 0.9003 | 0.9495 | 37.89 s | Deep Learning Benchmark |
| **HistGradientBoosting** | $\text{PM}_{10}$ Next-Hour | 36.85 | 58.73 | 0.6973 | 0.8415 | 2.10 s | Coarse Particulate Engine |
| **HistGradientBoosting** | $\text{PM}_{2.5}$ 6-Hour Ahead | 19.11 | 34.62 | 0.8412 | 0.9180 | 1.85 s | Extended Horizon Forecast |

*\*Note: Ridge Regression $R^2$ reported on validation split.*

---

## 3. Why HistGradientBoosting Was Selected as Champion

While Random Forest achieved marginally higher $R^2$ ($0.9096$ vs $0.9079$, a delta of $+0.0017$), **HistGradientBoosting was chosen as the operational champion** for three compelling engineering reasons:
1. **Lowest Mean Absolute Error:** HistGradientBoosting achieved the lowest MAE on the test set ($13.39\ \mu\text{g/m}^3$ vs $13.55\ \mu\text{g/m}^3$ for Random Forest). In public health monitoring, minimizing the average error across the entire population is more critical than optimizing variance alone.
2. **$14.8\times$ Faster Training & Inference Speed:** HistGradientBoosting trained in **1.62 seconds** compared to **23.95 seconds** for Random Forest. In a real-time system serving predictions for hundreds of stations, lightweight low-latency inference is paramount.
3. **Native Missing Value Handling:** Real-time sensor pipelines experience intermittent network and hardware dropouts. HistGradientBoosting evaluates optimal split pathways for `NaN` values directly without requiring synthetic imputation steps during real-time serving.

---

## 4. Why Deep Learning (CNN-LSTM) Did Not Outperform Gradient Boosting

In tabular environmental data, gradient boosted decision trees consistently outperform deep neural networks:
- **Tabular Inductive Bias:** Environmental tabular features (wind speed, boundary layer height, lag differences) have non-smooth, step-like relationships with air pollution. Tree-based partitioning naturally models these sharp threshold dynamics (e.g., thermal inversion triggers at $PBLH < 250\text{ m}$).
- **Sample Efficiency:** Neural networks require massive parameter spaces that easily overfit tabular correlations unless heavily regularized, resulting in higher test MAE ($14.72\ \mu\text{g/m}^3$).
- **Computational Overhead:** The CNN-LSTM model required **37.89 seconds** to train ($23.4\times$ longer than HistGradientBoosting) without delivering any performance gain.

---

## 5. Multi-Horizon and Multi-Pollutant Performance Analysis

### 5.1 Next-Hour vs. 6-Hour Lead Forecasting
- For next-hour ($t+1\text{h}$) $\text{PM}_{2.5}$, the model leverages strong atmospheric inertia (lag_1h correlation $r \approx 0.95$), achieving MAE $13.39\ \mu\text{g/m}^3$ and $R^2 = 0.9079$.
- For 6-hour-ahead ($t+6\text{h}$) $\text{PM}_{2.5}$, direct 1-hour autoregressive inertia is unavailable. The model relies on cyclical temporal patterns, half-diurnal lags (`lag_6h`, `lag_12h`), and weather reanalysis. While error increases to MAE $19.11\ \mu\text{g/m}^3$, the model retains strong predictive power with $R^2 = 0.8412$, providing actionable advance warning.

### 5.2 PM2.5 vs. PM10 Performance
- $\text{PM}_{2.5}$ prediction exhibits superior fit ($R^2 = 0.9079$) because fine combustion aerosols remain suspended for days and disperse in close accordance with regional meteorology.
- $\text{PM}_{10}$ prediction exhibits lower fit ($R^2 = 0.6973$, MAE $36.85\ \mu\text{g/m}^3$) due to localized mechanical fugitive dust sources (unpaved road dust, localized construction, demolition) that are poorly captured by regional $0.1^\circ$ meteorological grids.
