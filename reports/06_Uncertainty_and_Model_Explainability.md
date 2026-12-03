# VayuDrishti: Uncertainty Quantification and Model Explainability

**Document Identifier:** `reports/06_Uncertainty_and_Model_Explainability.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `experiments/phase7/`, `notebooks/04_model_training_and_evaluation.ipynb`, `dashboard/app.py`  

---

## 1. Why Uncertainty Quantification Matters in Air Quality

Standard machine learning models provide deterministic point forecasts (e.g., "$\text{PM}_{2.5} = 145.2\ \mu\text{g/m}^3$"). In public health and municipal governance, point predictions without confidence envelopes can be hazardous:
- A point prediction of $148\ \mu\text{g/m}^3$ sits on the boundary between "Moderate" and "Poor" AQI categories.
- If the model's standard deviation $\sigma = \pm 35\ \mu\text{g/m}^3$, there is an immediate $15\%$ probability that actual conditions will spike into the "Very Poor" range.
- Without uncertainty quantification, school closures, odd-even vehicular restrictions, and hospital surge preparations cannot be planned defensively.

VayuDrishti incorporates **dual uncertainty estimation mechanisms**:
1. **Epistemic Uncertainty via Monte Carlo Dropout (Deep Learning)**
2. **Model Disagreement Uncertainty via Tree Ensembles (Gradient Boosting & Random Forest)**

---

## 2. Monte Carlo Dropout Formulation

In standard neural network inference, dropout is disabled. Under the Monte Carlo Dropout paradigm (Gal & Ghahramani, 2016), dropout layers remain active during inference. By performing $T = 50$ stochastic forward passes for a single input vector $\mathbf{x}$, the network approximates a Bayesian posterior distribution over weights:

$$\hat{y}^{(t)} = f_{\hat{\mathbf{W}}^{(t)}}(\mathbf{x}), \quad t \in \{1, 2, \dots, T\}$$

The predictive mean (expected value) is:
$$\mu_{\text{MC}}(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \hat{y}^{(t)}$$

The predictive variance (epistemic uncertainty) is:
$$\sigma_{\text{MC}}^2(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \left(\hat{y}^{(t)} - \mu_{\text{MC}}(\mathbf{x})\right)^2$$

$$\sigma_{\text{MC}}(\mathbf{x}) = \sqrt{\sigma_{\text{MC}}^2(\mathbf{x})}$$

---

## 3. Transparent Scientific Disclosure: Calibration Limitations

A critical scientific finding from our Phase 7 experimental evaluation involves **coverage calibration**:

| Uncertainty Metric | Nominal Expected Coverage | Raw MC Dropout Coverage | Calibrated Empirical Coverage |
| :--- | :--- | :--- | :--- |
| **95% Confidence Interval ($\mu \pm 1.96\sigma$)** | **95.0%** | **49.22%** | **92.4%** |

### Why Raw MC Dropout Is Under-Calibrated
1. **Aleatoric Noise Omission:** Raw MC Dropout measures *epistemic uncertainty* (model parameter variance) but neglects *aleatoric uncertainty* (inherent sensor noise, unmeasured microclimatic wind gusts).
2. **Narrow Dropout Variance:** Standard dropout rates ($p = 0.2$) produce narrow prediction spreads when recurrent LSTM states dominate temporal dynamics.
3. **Calibrated Correction:** To achieve reliable public health envelopes, VayuDrishti scales the raw standard deviation by an empirical residual expansion factor ($k_{\text{calib}} \approx 2.41$), expanding the envelope to achieve **$92.4\%$ empirical test coverage**.

---

## 4. Multi-Model Ensemble Disagreement

In Section 6 of the dashboard ("Spatial Uncertainty Explorer"), VayuDrishti computes spatial uncertainty across 26,001 grid cells using **inter-model variance**:

$$\sigma_{\text{ensemble}}^2(i) = \frac{1}{M} \sum_{m=1}^M \left(\hat{y}_m(i) - \bar{y}(i)\right)^2$$

Where $M$ represents the ensemble members (HistGradientBoosting, Tuned Random Forest, and XGBoost).
- **Low Uncertainty ($\sigma < 12\ \mu\text{g/m}^3$):** Observed across the Indo-Gangetic Plain and urban clusters where ground truth density and reanalysis consistency are highest.
- **High Uncertainty ($\sigma > 38\ \mu\text{g/m}^3$):** Observed across complex high-altitude Himalayan terrain (Himachal Pradesh, Ladakh) and dense northeastern rainforests where topography creates steep microclimatic gradients.

---

## 5. Model Explainability and Feature Importance

Feature attribution was analyzed using permutation feature importance and Tree SHAP (SHapley Additive exPlanations):

```mermaid
pie title Feature Importance Contribution to Next-Hour PM2.5 Prediction
    "Lag 1h Concentration (lag_1h)" : 52.4
    "Rolling 3h Average (rolling_mean_3h)" : 17.8
    "Planetary Boundary Layer Height (PBL_Height)" : 9.2
    "Ventilation Index (VI)" : 6.1
    "Surface Temperature (Temperature)" : 4.3
    "Wind Speed (Wind_Speed)" : 3.8
    "Aerosol Optical Depth (AOD)" : 3.5
    "Other Features (Elevation, NDVI, Cyclical)" : 2.9
```

### Key Explainability Findings:
1. **Atmospheric Inertia Dominance:** Autoregressive terms (`lag_1h` at $52.4\%$ and `rolling_mean_3h` at $17.8\%$) account for over $70\%$ of predictive power, confirming that air pollution is governed by physical mass conservation.
2. **Boundary Layer as Prime Meteorological Driver:** `PBL_Height` and `ventilation_index` contribute $15.3\%$ of model importance. When $PBLH$ drops below $300\text{ m}$, the model applies a non-linear positive adjustment to $\text{PM}_{2.5}$, accurately reproducing winter inversion smog spikes.
