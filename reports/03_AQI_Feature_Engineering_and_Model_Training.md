# VayuDrishti: AQI Feature Engineering and Model Training

**Document Identifier:** `reports/03_AQI_Feature_Engineering_and_Model_Training.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/features/feature_store.py`, `src/models/train.py`, `notebooks/04_model_training_and_evaluation.ipynb`  

---

## 1. Feature Engineering Architecture

Air quality exhibits strong diurnal, weekly, and seasonal periodicity, as well as atmospheric inertia. The VayuDrishti feature pipeline constructs **32 engineered predictors** divided into four logical groups:

```mermaid
graph TD
    subgraph "Raw Ingestion"
        T["Timestamp (UTC / IST)"]
        P["Ground PM2.5 / PM10 Series"]
        M["ERA5 Reanalysis Fields"]
        S["MODIS AOD & Static Geography"]
    end

    subgraph "Feature Generation (32 Total Features)"
        F1["Temporal & Cyclical Features (8)<br>hour, dow, month, weekend, sin/cos hour, sin/cos month"]
        F2["Autoregressive & Rolling Features (9)<br>lag_1h, lag_2h, lag_3h, lag_6h, lag_12h, lag_24h, roll_3h, roll_6h, roll_24h"]
        F3["Meteorological Features (7)<br>Temp, RH, Wind Speed, Rainfall, PBLH, VI, DewPoint"]
        F4["Satellite & Geographic Features (8)<br>AOD, aod_count, aod_avail, elevation, NDVI, pop_density, meteo_avail, lag_days"]
    end

    subgraph "Training Corpus"
        MAT["Station Hourly Feature Matrix (204,843 samples x 32 features)"]
    end

    T --> F1
    P --> F2
    M --> F3
    S --> F4

    F1 --> MAT
    F2 --> MAT
    F3 --> MAT
    F4 --> MAT
```

---

## 2. Complete 32-Feature Specification

| No. | Feature Name | Category | Type | Physical Meaning & Engineering Purpose |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `hour` | Temporal | Integer | Hour of day ($0 - 23$), captures traffic peaks |
| 2 | `day_of_week` | Temporal | Integer | Day of week ($0 = \text{Mon}, 6 = \text{Sun}$) |
| 3 | `month` | Temporal | Integer | Month of year ($1 - 12$), captures winter vs monsoon |
| 4 | `is_weekend` | Temporal | Binary | $1$ if Saturday or Sunday, captures industrial slowdown |
| 5 | `sin_hour` | Cyclical | Float | $\sin(2\pi \cdot \text{hour} / 24)$, preserves circular 23h $\to$ 0h continuity |
| 6 | `cos_hour` | Cyclical | Float | $\cos(2\pi \cdot \text{hour} / 24)$ |
| 7 | `sin_month` | Cyclical | Float | $\sin(2\pi \cdot \text{month} / 12)$, smooth seasonal transition |
| 8 | `cos_month` | Cyclical | Float | $\cos(2\pi \cdot \text{month} / 12)$ |
| 9 | `lag_1h` | Autoregressive | Float | Concentration at $t-1\text{h}$ (immediate atmospheric inertia) |
| 10 | `lag_2h` | Autoregressive | Float | Concentration at $t-2\text{h}$ |
| 11 | `lag_3h` | Autoregressive | Float | Concentration at $t-3\text{h}$ |
| 12 | `lag_6h` | Autoregressive | Float | Concentration at $t-6\text{h}$ (half-diurnal cycle) |
| 13 | `lag_12h` | Autoregressive | Float | Concentration at $t-12\text{h}$ (diurnal inversion point) |
| 14 | `lag_24h` | Autoregressive | Float | Concentration at $t-24\text{h}$ (daily persistence) |
| 15 | `rolling_mean_3h` | Smoothing | Float | 3-hour backward moving average (removes transient noise) |
| 16 | `rolling_mean_6h` | Smoothing | Float | 6-hour backward moving average |
| 17 | `rolling_mean_24h`| Smoothing | Float | 24-hour backward moving average (chronic exposure baseline) |
| 18 | `Temperature` | Meteorological | Float | Surface 2m temperature ($^{\circ}\text{C}$) |
| 19 | `Relative_Humidity` | Meteorological | Float | 2m relative humidity ($\%$) |
| 20 | `Wind_Speed` | Meteorological | Float | 10m horizontal wind velocity ($\text{m/s}$) |
| 21 | `Rainfall` | Meteorological | Float | Surface precipitation accumulation ($\text{mm}$) |
| 22 | `PBL_Height` | Meteorological | Float | Boundary layer depth ($\text{m}$) |
| 23 | `ventilation_index`| Meteorological | Float | Flushing index: $PBLH \times WS$ ($\text{m}^2/\text{s}$) |
| 24 | `dew_point_approx` | Meteorological | Float | Dew point estimation ($^{\circ}\text{C}$) |
| 25 | `AOD` | Satellite | Float | Aerosol Optical Depth ($550\text{ nm}$) |
| 26 | `aod_scan_count` | Satellite | Integer | Number of valid satellite pixel scans |
| 27 | `aod_available` | Satellite | Binary | $1$ if AOD observed, $0$ if obscured by clouds |
| 28 | `elevation_m` | Geographic | Float | Elevation above mean sea level ($\text{m}$) |
| 29 | `NDVI` | Satellite | Float | Normalized Difference Vegetation Index (biomass/dust buffer) |
| 30 | `population_density_2025` | Demographic | Float | Estimated persons per square kilometer |
| 31 | `meteo_available`| Quality | Binary | Flag indicating availability of ERA5 meteorological observation |
| 32 | `environmental_feature_lag_days` | Temporal | Integer | Alignment offset for daily environmental layers ($0$ or $1$) |

---

## 3. Rigorous Chronological Dataset Partitioning

In environmental time series, standard random $K$-fold cross-validation is **invalid** because shuffling randomly leaks future information into past prediction windows. To ensure true generalizability, VayuDrishti strictly splits data **chronologically**:

- **Training Partition (January 1, 2024 to May 31, 2025):** 84,137 hourly samples ($47.4\%$). Used for feature calculation, imputer fitting, scaler fitting, and model optimization.
- **Validation Partition (June 1, 2025 to October 31, 2025):** 45,649 hourly samples ($25.7\%$). Used for hyperparameter tuning, tree depth pruning, and early stopping.
- **Test Holdout Partition (November 1, 2025 to February 2026):** 47,854 hourly samples ($26.9\%$). Held completely untouched until final evaluation. Contains the severe North Indian winter pollution peak.

---

## 4. Machine Learning Algorithms Evaluated

To establish an authoritative benchmark, four diverse algorithm families were trained under identical chronological splits:

### 4.1 Benchmark 1: Naive Persistence
Assumes next-hour pollution equals current pollution:
$$\hat{y}_{t+1} = y_t$$
Provides the non-trivial lower bound that any viable machine learning model must beat.

### 4.2 Benchmark 2: Regularized Linear Regression (Ridge)
Fits a linear hyperplane with $L_2$ weight penalty to prevent multicollinearity among collinear lag features:
$$\min_w \|Xw - y\|_2^2 + \alpha \|w\|_2^2 \quad (\alpha = 1.0)$$

### 4.3 Benchmark 3: Tuned Random Forest Regressor
An ensemble of 150 decorrelated decision trees using bootstrap aggregating (bagging):
$$\hat{y} = \frac{1}{B} \sum_{b=1}^B T_b(X)$$
Configured with `n_estimators=150`, `max_depth=16`, `min_samples_split=4`, `n_jobs=-1`.

### 4.4 Benchmark 4: XGBoost Regressor
Gradient boosted decision trees using exact greedy histogram split finding and second-order Taylor expansion loss:
Configured with `n_estimators=400`, `learning_rate=0.04`, `max_depth=6`, `subsample=0.85`, `reg_alpha=0.5`, `reg_lambda=1.5`, early stopping at 83 rounds.

### 4.5 Champion Model: HistGradientBoostingRegressor
Scikit-learn's optimized gradient boosted tree implementation inspired by LightGBM:
- Automatically bins continuous numeric features into 256 integer bins, reducing split evaluation complexity from $\mathcal{O}(N \log N)$ to $\mathcal{O}(K)$ where $K=256$.
- Natively routes missing values (`NaN`) to whichever child branch minimizes training loss.
- Configured with `max_iter=300`, `learning_rate=0.05`, `max_depth=10`, `min_samples_leaf=20`, `l2_regularization=1.0`.

### 4.6 Deep Learning Benchmark: CNN-LSTM Hybrid
A hybrid neural network combining a 1D Convolutional layer (local temporal feature extraction) and a Long Short-Term Memory layer (recurrent state tracking):
- Conv1D (32 filters, kernel size 3, ReLU) $\to$ MaxPooling1D $\to$ LSTM (64 hidden units, dropout 0.2) $\to$ Dense (32 units) $\to$ Linear Output.
- Trained using Adam optimizer ($lr=0.001$, loss = MSE).
