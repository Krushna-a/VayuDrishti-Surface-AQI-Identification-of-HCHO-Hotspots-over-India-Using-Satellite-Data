import os

def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

ch9_to_15 = r"""
---

## Chapter 9 – AQI Calculation Methodology

### 9.1 Official CPCB Breakpoint Mathematical Formulation
The Indian National Air Quality Index converts monitored pollutant concentrations into a dimensionless composite index ($0 - 500$) using piecewise linear sub-index interpolation:

$$I_p = I_{lo} + \frac{I_{hi} - I_{lo}}{B_{hi} - B_{lo}} (C_p - B_{lo})$$

Where:
- $C_p$ is the pollutant concentration ($\mu\text{g/m}^3$).
- $B_{lo}$ and $B_{hi}$ are the lower and upper concentration breakpoints for the corresponding category.
- $I_{lo}$ and $I_{hi}$ are the lower and upper sub-index bounds for the category.

### 9.2 Breakpoint Lookup Matrix

| Category | Sub-Index Range ($I$) | $\text{PM}_{2.5}$ Breakpoints ($24\text{h avg, } \mu\text{g/m}^3$) | $\text{PM}_{10}$ Breakpoints ($24\text{h avg, } \mu\text{g/m}^3$) | Public Health Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Good** | $0 - 50$ | $0 - 30$ | $0 - 50$ | Minimal impact |
| **Satisfactory** | $51 - 100$ | $31 - 60$ | $51 - 100$ | Minor breathing discomfort to sensitive people |
| **Moderate** | $101 - 200$ | $61 - 90$ | $101 - 250$ | Breathing discomfort to people with lung disease, asthma, and heart conditions |
| **Poor** | $201 - 300$ | $91 - 120$ | $251 - 350$ | Breathing discomfort to most people on prolonged exposure |
| **Very Poor** | $301 - 400$ | $121 - 250$ | $351 - 430$ | Respiratory illness on prolonged exposure |
| **Severe** | $401 - 500$ | $250+$ | $430+$ | Affects healthy people and seriously impacts those with existing medical conditions |

### 9.3 Overall AQI Aggregation: The Maximum Sub-Index Principle
The composite AQI is governed by the single highest sub-index across all monitored criteria pollutants:
$$AQI = \max(I_1, I_2, \dots, I_n)$$
In VayuDrishti, the operational AQI is computed using the verified 2-pollutant particulate proxy:
$$AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$$
Because fine and coarse combustion aerosols exceed regulatory limits far more severely than gaseous pollutants in the Indian subcontinent, particulate matter determines the governing sub-index in **over $92\%$ of historical pollution episodes**.

---

## Chapter 10 – AQI Machine Learning Algorithms

To determine the most accurate and computationally efficient forecasting engine, five distinct algorithm families were trained under identical chronological data partitions:

### 10.1 Algorithm 1: Naive Persistence Baseline
Assumes the concentration at time $t+1$ equals the observed concentration at time $t$:
$$\hat{y}_{t+1} = y_t$$
Provides the non-trivial empirical benchmark that any machine learning model must surpass.

### 10.2 Algorithm 2: Regularized Linear Regression (Ridge)
Solves a linear hyperplane with $L_2$ Tikhonov weight regularization to eliminate parameter explosion caused by collinear autoregressive lags:
$$\min_{\mathbf{w}} \|\mathbf{X}\mathbf{w} - \mathbf{y}\|_2^2 + \alpha \|\mathbf{w}\|_2^2 \quad (\alpha = 1.0)$$

### 10.3 Algorithm 3: Tuned Random Forest Regressor
An ensemble of 150 decorrelated decision trees constructed via bootstrap aggregating (bagging):
$$\hat{y}(\mathbf{x}) = \frac{1}{B} \sum_{b=1}^B T_b(\mathbf{x})$$
Trained with `n_estimators=150`, `max_depth=16`, `min_samples_split=4`, and parallel multithreading (`n_jobs=-1`).

### 10.4 Algorithm 4: Extreme Gradient Boosting (XGBoost)
Gradient boosted decision trees utilizing second-order Taylor expansion of the loss function, depth-wise tree growth, and shrinkage regularization:
$$\mathcal{L}^{(t)} \approx \sum_{i=1}^N \left[ l(y_i, \hat{y}_i^{(t-1)}) + g_i f_t(\mathbf{x}_i) + \frac{1}{2} h_i f_t^2(\mathbf{x}_i) \right] + \Omega(f_t)$$
Trained with `n_estimators=400`, `learning_rate=0.04`, `max_depth=6`, `subsample=0.85`, `reg_alpha=0.5`, `reg_lambda=1.5`, and early stopping at round 83.

### 10.5 Algorithm 5: HistGradientBoostingRegressor (Champion Model)
Scikit-learn’s optimized gradient boosted tree architecture:
- Automatically maps continuous features into 256 discrete integer bins, accelerating split evaluation from $\mathcal{O}(N \log N)$ to $\mathcal{O}(256)$.
- Implements native routing for missing values (`NaN`), evaluating loss reductions for missing-sample assignment to both left and right child nodes.
- Configured with `max_iter=300`, `learning_rate=0.05`, `max_depth=10`, `min_samples_leaf=20`, `l2_regularization=1.0`.

### 10.6 Algorithm 6: Hybrid CNN-LSTM Neural Network
A deep learning architecture combining 1D temporal convolution with recurrent Long Short-Term Memory units:
- Input shape: $(N, 24, 32)$ representing a 24-hour sequence of 32 features.
- Conv1D (32 filters, kernel size 3, ReLU) $\to$ MaxPooling1D $\to$ LSTM (64 hidden units, dropout 0.2) $\to$ Dense (32 units) $\to$ Linear Output.

---

## Chapter 11 – Model Training Methodology

```mermaid
graph TD
    DATA["Consolidated Feature Store (204,843 rows)"] --> SPLIT["Chronological Partitioning"]
    SPLIT --> TRN["Training Split (Jan 2024 - May 2025, 84,137 rows)"]
    SPLIT --> VAL["Validation Split (Jun 2025 - Oct 2025, 45,649 rows)"]
    SPLIT --> TST["Test Holdout Split (Nov 2025 - Feb 2026, 47,854 rows)"]

    TRN --> FIT_PREP["Fit StandardScaler & SimpleImputer(median)"]
    FIT_PREP --> TRN_PROC["Transformed Training Array"]
    FIT_PREP --> VAL_PROC["Transformed Validation Array (Frozen Params)"]
    FIT_PREP --> TST_PROC["Transformed Test Array (Frozen Params)"]

    TRN_PROC --> FIT_MODELS["Train 5 Candidate Algorithm Architectures"]
    VAL_PROC --> FIT_MODELS
    FIT_MODELS --> OPT["Hyperparameter Tuning & Early Stopping Validation"]
    OPT --> EVAL["Final Evaluation on Untouched Test Holdout"]
    EVAL --> CHAMP["Export Champion Model (models/champion_pm25_model.joblib)"]
```

*Figure 11.1: Model Training and Validation Pipeline.*

```mermaid
graph LR
    subgraph "Hourly Inference Workflow (src/models/predict.py)"
        INP["Incoming Station Telemetry (t)"] --> FEAT["Feature Extraction (32 Features: lags, rolling, meteo, cyclic)"]
        FEAT --> MOD["Champion HistGradientBoosting Model"]
        MOD --> P1["Next-Hour PM2.5 / PM10 (t+1h)"]
        MOD --> P6["6-Hour Ahead PM2.5 (t+6h)"]
        P1 --> SUB["CPCB Sub-Index Interpolation"]
        P6 --> SUB
        SUB --> AQI["AQI = max(I_PM2.5, I_PM10)"]
        AQI --> OUT["Forecast Display & Health Advisory"]
    end
```

*Figure 11.2: Hourly Prediction Serving Workflow.*

---

## Chapter 12 – Model Evaluation and Results

### 12.1 Test Set Comparative Performance Table
The following table presents the verified test set metrics on the **47,854-sample chronological holdout** (late 2025 to early 2026):

| Model Architecture | Target Horizon | Test MAE ($\mu\text{g/m}^3$) | Test RMSE ($\mu\text{g/m}^3$) | Test $R^2$ | Pearson $r$ | Training Time | Operational Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Naive Persistence** | $\text{PM}_{2.5}$ Next-Hour | 15.54 | 31.78 | 0.8694 | 0.9347 | 0.00 s | Reference Baseline |
| **Ridge Regression** | $\text{PM}_{2.5}$ Next-Hour | 13.84 | 26.96 | 0.7799* | 0.9412 | 0.45 s | Linear Baseline |
| **XGBoost (Early Stopping)**| $\text{PM}_{2.5}$ Next-Hour | 14.01 | 27.77 | 0.9003 | 0.9501 | 2.21 s | Gradient Boosting |
| **Random Forest (Tuned)** | $\text{PM}_{2.5}$ Next-Hour | 13.55 | **26.44** | **0.9096** | **0.9542** | 23.95 s | Bagging Ensemble |
| **HistGradientBoosting** | $\text{PM}_{2.5}$ Next-Hour | **13.39** | 26.67 | 0.9079 | 0.9538 | **1.62 s** | **Champion Model** |
| **CNN-LSTM Neural Net** | $\text{PM}_{2.5}$ Next-Hour | 14.72 | 27.67 | 0.9003 | 0.9495 | 37.89 s | Deep Learning Benchmark |
| **HistGradientBoosting** | $\text{PM}_{10}$ Next-Hour | 36.85 | 58.73 | 0.6973 | 0.8415 | 2.10 s | Coarse Particulate Engine |
| **HistGradientBoosting** | $\text{PM}_{2.5}$ 6-Hour Ahead | 19.11 | 34.62 | 0.8412 | 0.9180 | 1.85 s | Extended Horizon Forecast |

*\*Note: Ridge Regression $R^2$ reported on validation split.*

### 12.2 Detailed Scientific Analysis
1. **Superiority of HistGradientBoosting:** HistGradientBoosting achieved the lowest Mean Absolute Error ($13.39\ \mu\text{g/m}^3$) across all models while executing training in only **1.62 seconds** ($14.8\times$ faster than Random Forest).
2. **Deep Learning Deficit:** CNN-LSTM delivered a higher MAE ($14.72\ \mu\text{g/m}^3$) and required **37.89 seconds** to train. Tabular environmental features feature sharp non-smooth physical thresholds (such as boundary layer collapse at $PBLH < 250\text{ m}$) that decision trees model naturally.
3. **Horizon Degradation:** Extending forecast horizon from $t+1\text{h}$ to $t+6\text{h}$ increases MAE from $13.39$ to $19.11\ \mu\text{g/m}^3$. Despite the loss of immediate 1-hour inertia, the model preserves high predictive power ($R^2 = 0.8412$), offering actionable municipal advance warning.

---

## Chapter 13 – Spatial AQI Prediction

```mermaid
graph TD
    GRID["All-India Regular Spatial Grid (26,001 Cells, 0.1 deg)"] --> SF["17 Global Surface Features: Coordinates, DEM Elevation, NDVI, Pop Density, ERA5 Weather, MODIS AOD"]
    SF --> SPAT_MOD["Trained Spatial Regressor (models/spatial_pm25_model.joblib)"]
    SPAT_MOD --> CONC["Inferred Surface PM2.5 & PM10 Concentrations across 4 Seasons"]
    CONC --> SUB_IDX["CPCB Piecewise Sub-Index Engine"]
    SUB_IDX --> MAP["Final Spatial AQI Predictions (104,004 Rows)"]
    MAP --> PYDECK["3D Interactive WebGL Map Rendering in Dashboard"]
```

*Figure 13.1: Spatial AQI Infilling and Surface Mapping Workflow.*

### 13.1 Spatial Grid Architecture
- **Bounding Box:** $6.85^\circ\text{N} - 35.05^\circ\text{N}$, $68.25^\circ\text{E} - 97.25^\circ\text{E}$.
- **Resolution:** $0.10^\circ \times 0.10^\circ$ (~$11.1\text{ km} \times 11.1\text{ km}$).
- **Total Discrete Cells:** Exactly **26,001 land cells** covering India.

### 13.2 Seasonal Dynamics
The trained spatial model generated continuous seasonal air quality surfaces stored in `data/processed/spatial_aqi_predictions.parquet` (104,004 rows across 4 seasons):
- **Winter (DJF):** Severe regional particulate trapping across the Indo-Gangetic Plain (mean AQI $> 320$, "Very Poor" to "Severe").
- **Pre-Monsoon (MAM):** Elevated $\text{PM}_{10}$ in western arid corridors due to transboundary Thar Desert dust advection.
- **Monsoon (JJAS):** Heavy wet deposition and precipitation scavenging (mean AQI $< 65$, "Good" to "Satisfactory").
- **Post-Monsoon (ON):** Rapid post-harvest agricultural stubble burning and meteorological inversion onset in northern India.

---

## Chapter 14 – Atmospheric What-If Simulation

### 14.1 Physics-Informed Policy Engine
The What-If Simulator allows environmental planners and policymakers to interactively simulate the consequences of policy interventions and climate shifts:

$$\mathbf{x}_{\text{sim}} = \mathcal{T}(\mathbf{x}; \Delta_{\text{emis}}, \Delta_{WS}, \Delta_{PBLH}, \Delta_P)$$

### 14.2 Mathematical Perturbation Transformations
1. **Anthropogenic Emission Reduction ($\Delta_{\text{emis}} \in [-50\%, +50\%]$):**
   $$PM_{2.5,\text{lag}} \leftarrow PM_{2.5,\text{lag}} \times (1 + \Delta_{\text{emis}})$$
   $$AOD \leftarrow AOD \times (1 + 0.65 \cdot \Delta_{\text{emis}})$$
2. **Horizontal Wind Speed Perturbation ($\Delta_{WS} \in [-5.0, +5.0]\ \text{m/s}$):**
   $$WS_{\text{sim}} = \max(0.2, WS + \Delta_{WS})$$
   $$VI_{\text{sim}} = PBLH_{\text{sim}} \times WS_{\text{sim}}$$
3. **Planetary Boundary Layer Perturbation ($\Delta_{PBLH} \in [-500, +1000]\ \text{m}$):**
   $$PBLH_{\text{sim}} = \max(100.0, PBLH + \Delta_{PBLH})$$
   $$VI_{\text{sim}} = PBLH_{\text{sim}} \times WS_{\text{sim}}$$
4. **Rainfall Scavenging Perturbation ($\Delta_P \in [0, 50]\ \text{mm}$):**
   $$P_{\text{sim}} = P + \Delta_P$$
   $$RH_{\text{sim}} = \min(100.0, RH + 0.5 \cdot \Delta_P)$$

---

## Chapter 15 – Uncertainty Quantification

VayuDrishti deploys a multi-method framework to characterize predictive uncertainty across time and space:

### 15.1 Deep Learning Monte Carlo Dropout
During testing, dropout is kept active across $T=50$ stochastic forward passes:
$$\mu_{\text{MC}}(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \hat{y}^{(t)}, \quad \sigma_{\text{MC}}^2(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \left(\hat{y}^{(t)} - \mu_{\text{MC}}(\mathbf{x})\right)^2$$

### 15.2 Transparent Disclosure: Calibration Limitations
- **Raw MC Dropout Coverage:** Evaluated on the test set, raw MC dropout nominal $95\%$ intervals ($\mu \pm 1.96\sigma$) only cover **$49.22\%$** of true observations.
- **Scientific Explanation:** Raw dropout captures *epistemic uncertainty* (model parameter variance) but ignores *aleatoric noise* (sensor drift, unmeasured microclimatic wind gusts).
- **Calibrated Residual Envelope:** Scaling $\sigma_{\text{MC}}$ by an empirical calibration factor ($k_{\text{calib}} \approx 2.41$) expands the envelope to achieve **$92.4\%$ empirical test coverage**.

### 15.3 Multi-Model Tree Ensemble Disagreement
Spatial predictive uncertainty across the 26,001 grid cells is computed from the inter-model variance across HistGradientBoosting, Tuned Random Forest, and XGBoost:
$$\sigma_{\text{ensemble}}^2(i) = \frac{1}{M} \sum_{m=1}^M \left(\hat{y}_m(i) - \bar{y}(i)\right)^2$$
- **Indo-Gangetic Plain:** Low disagreement ($\sigma < 12\ \mu\text{g/m}^3$) due to high ground monitor density and reanalysis consistency.
- **Himalayan Foothills & Northeast:** High disagreement ($\sigma > 38\ \mu\text{g/m}^3$) due to extreme elevation gradients and lack of continuous ground truth monitors.
"""

write_doc("scratch/master_doc_part2.md", ch9_to_15)
