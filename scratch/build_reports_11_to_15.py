import os

def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

# -------------------------------------------------------------
# 11_Dashboard_User_Manual.md
# -------------------------------------------------------------
doc_11 = r"""# VayuDrishti: Dashboard User Manual

**Document Identifier:** `reports/11_Dashboard_User_Manual.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Target Module:** `dashboard/app.py`  

---

## 1. Launching the Web Platform

To launch the interactive VayuDrishti dashboard on a local workstation:

```bash
# Activate python virtual environment (if applicable)
.\.venv\Scripts\Activate.ps1

# Launch Streamlit server
python -m streamlit run dashboard/app.py
```

The application initializes the model cache and starts serving at `http://localhost:8501`.

---

## 2. Walkthrough of the Eight Functional Modules

### Module 1: National Overview & Real-Time Gauges
- **Purpose:** Provides executive summary metrics and national pollution alert levels.
- **Visuals:** Metric cards displaying current national mean $\text{PM}_{2.5}$, $\text{PM}_{10}$, estimated AQI, and the total count of active CPCB stations reporting in the benchmark store.
- **Interactive Control:** Filter by geographical zone (North, South, East, West, Central).

### Module 2: India-Wide Spatial AQI Heatmap (26,001 Grid Cells)
- **Purpose:** Visualizes estimated surface air quality across all 26,001 grid cells at $0.1^\circ$ resolution (~$11.1\text{ km}$).
- **Visuals:** GPU-accelerated PyDeck 3D hexagonal/grid column map color-coded by the official CPCB color palette (Green $\to$ Yellow $\to$ Orange $\to$ Red $\to$ Purple $\to$ Maroon).
- **Interactive Controls:**
  - **Season Selector:** Switch between Winter (DJF), Pre-Monsoon (MAM), Monsoon (JJAS), and Post-Monsoon (ON).
  - **Target Pollutant:** Toggle between Predicted $\text{PM}_{2.5}$, Predicted $\text{PM}_{10}$, and Calculated AQI.

### Module 3: Multi-Horizon Station Forecasting (1h & 6h Leads)
- **Purpose:** Generates forward-looking hourly pollution forecasts for individual monitoring sites.
- **Visuals:** Plotly interactive time series displaying historical ground observations alongside $t+1\text{h}$ and $t+6\text{h}$ machine learning forecasts with confidence bands.
- **Interactive Controls:**
  - **Station Selector:** Choose from the 13 benchmark stations (e.g., `site_1406` Rohini, `site_166` Anand Vihar).
  - **Forecast Horizon:** Toggle next-hour ($t+1\text{h}$) vs. 6-hour-ahead ($t+6\text{h}$) lead times.

### Module 4: CPCB Station Network Health Diagnostic
- **Purpose:** Evaluates sensor data integrity and data completeness across ground monitors.
- **Visuals:** Completeness heatmaps, missing data percentage bars, and physical range compliance audits.
- **Utility:** Enables municipal authorities to identify malfunctioning sensors requiring field maintenance.

### Module 5: Atmospheric What-If Policy Simulator
- **Purpose:** Allows environmental planners to simulate the impact of emission curbs and meteorological shifts.
- **Interactive Sliders:**
  - **Emission Perturbation ($\Delta_{\text{emis}}$):** $-50\%$ to $+50\%$ in steps of $5\%$.
  - **Wind Speed Delta ($\Delta_{WS}$):** $-5.0\text{ m/s}$ to $+5.0\text{ m/s}$.
  - **Boundary Layer Delta ($\Delta_{PBLH}$):** $-500\text{ m}$ to $+1000\text{ m}$.
  - **Rainfall Scavenging ($\Delta_P$):** $0\text{ mm}$ to $50\text{ mm}$.
- **Output:** Dynamic before-and-after gauge comparison with calculated delta ($\Delta \text{AQI}$) and category transition indicators.

### Module 6: Spatial Uncertainty & Disagreement Explorer
- **Purpose:** Displays model confidence and predictive variance across India.
- **Visuals:** Spatial standard deviation ($\sigma$) heatmaps derived from tree ensemble disagreement (HistGradientBoosting, Random Forest, XGBoost) and deep learning Monte Carlo Dropout.
- **Utility:** Flags geographic zones where predictions carry higher uncertainty due to sparse sensor density or steep mountain topography.

### Module 7: Comparative Model Performance Benchmarks
- **Purpose:** Academic evaluation dashboard presenting comparative model metrics.
- **Visuals:** Radar charts, error distribution histograms, and tabular comparisons across Naive Persistence, Ridge Regression, Tuned Random Forest, XGBoost, and Champion HistGradientBoosting.

### Module 8: Satellite HCHO Hotspot & Source Intelligence
- **Purpose:** Dedicated analytical portal for Sentinel-5P TROPOMI formaldehyde columns and emission source tracking.
- **Visuals:**
  - **TROPOMI Column Heatmap:** Continuous seasonal formaldehyde distribution across 26,001 grid cells.
  - **DBSCAN Hotspot Clusters:** 29 discovered regional clusters with geographic centroids and persistence ratings.
  - **FRP Cross-Lag Analysis:** Plotly correlation curve proving peak fire coupling ($r = 0.9792$ at $\tau = 1\text{ day}$ in Punjab).
  - **48-Hour Backward Trajectory:** Visual wind advection path tracing smoke transport down the Indo-Gangetic Plain into Delhi NCR.
"""

# -------------------------------------------------------------
# 12_Project_Demonstration_and_Viva_Guide.md
# -------------------------------------------------------------
doc_12 = r"""# VayuDrishti: Project Demonstration and Viva Guide

**Document Identifier:** `reports/12_Project_Demonstration_and_Viva_Guide.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Target Audience:** Students defending their B.Tech capstone and faculty evaluators  

---

## 1. Two-Minute Elevator Pitch

> "Respected evaluators, **VayuDrishti** is an integrated environmental intelligence platform engineered to address India's air pollution crisis. Current monitoring suffers from two fundamental flaws: ground stations cover only a tiny fraction of India's geography, and they completely ignore volatile organic precursors like Formaldehyde ($\text{HCHO}$).
> 
> VayuDrishti solves this with **two strictly decoupled analytical engines**:
> 1. An **AQI Prediction Engine** trained on over 204,000 hourly ground records from CPCB stations. Our champion HistGradientBoosting model predicts next-hour and 6-hour particulate concentrations with an $R^2$ of $0.9079$ and MAE of $13.39\ \mu\text{g/m}^3$, infilling continuous air quality across 26,001 grid cells covering the entire country.
> 2. A **Satellite HCHO Hotspot Engine** processing Copernicus Sentinel-5P TROPOMI retrievals. Using seasonal Z-score anomalies and Haversine DBSCAN clustering, we discovered 29 persistent regional emission hotspots, and empirically proved crop-fire causality using NASA Fire Radiative Power lag correlation ($r = 0.9792$ at $\tau=1\text{ day}$ in Punjab).
> 
> Everything is verified by 36 automated tests and accessible through an interactive Streamlit intelligence dashboard featuring an atmospheric what-if simulator."

---

## 2. Step-by-Step Live Demonstration Script

When presenting to evaluators, execute this exact sequence:

1. **Step 1: Open the Dashboard (Module 1 - National Overview):**
   - Highlight the clean layout and current national summary metrics.
   - Mention that data comes from 13 verified CPCB stations across 8 states/UTs.
2. **Step 2: Demonstrate the India-Wide Spatial Heatmap (Module 2):**
   - Switch the season slider from *Monsoon (JJAS)* to *Winter (DJF)*.
   - Show how the Indo-Gangetic Plain turns dark red/purple, visually demonstrating seasonal meteorological trapping.
   - Explain that this map represents 26,001 discrete grid cells at $0.1^\circ$ resolution.
3. **Step 3: Show Multi-Horizon Forecasting (Module 3):**
   - Select station `site_166` (Anand Vihar, Delhi).
   - Display the $t+1\text{h}$ prediction curve tracking the real observation closely.
   - Switch to $t+6\text{h}$ lead time and explain how the model captures half-diurnal trends.
4. **Step 4: Engage the What-If Simulator (Module 5):**
   - Move the *Emission Reduction* slider to $-30\%$.
   - Move the *Wind Speed* slider to $+2.0\text{ m/s}$.
   - Point to the live gauge transitioning from "Severe" (412) to "Very Poor" (335), highlighting how the physics-informed ventilation index ($VI = PBLH \times WS$) drives the improvement.
5. **Step 5: Demonstrate HCHO Hotspot Intelligence (Module 8):**
   - Show the 29 DBSCAN clusters.
   - Select **Cluster 3 (Punjab Agricultural Belt)**.
   - Open the **FRP Lag Correlation Plot** and point to the sharp peak at $\tau = +1\text{ day}$ ($r = 0.9792$), explaining the 1-day chemical oxidation lag.
   - Display the **48-Hour Backward Wind Trajectory** tracing air parcels from Delhi northwest back into Punjab.

---

## 3. Top 25 Core Viva Questions and Concise Answers

### Q1: What is the difference between PM2.5 and PM10?
**Answer:** $\text{PM}_{2.5}$ particles have an aerodynamic diameter $< 2.5\ \mu\text{m}$ (fine combustion aerosols from vehicles, biomass, and power plants that penetrate deep into the alveoli). $\text{PM}_{10}$ particles are $< 10\ \mu\text{m}$ (coarse mechanical dust from roads, construction, and windblown soil).

### Q2: Why did you choose HistGradientBoosting as your champion model?
**Answer:** HistGradientBoosting delivered the lowest test MAE ($13.39\ \mu\text{g/m}^3$) with near-peak $R^2$ ($0.9079$), while training in just **1.62 seconds** ($14.8\times$ faster than Random Forest). Additionally, it natively routes missing values (`NaN`) without synthetic imputation.

### Q3: Why did deep learning (CNN-LSTM) not beat gradient boosting?
**Answer:** Tabular environmental data consists of heterogeneous physical variables with non-smooth thresholds (e.g., boundary layer collapse). Tree-based partitioning models threshold dynamics naturally, whereas neural networks struggle on tabular data without massive hyperparameter tuning and tend to overfit.

### Q4: How did you prevent data leakage during time series modeling?
**Answer:** We strictly split data **chronologically** (Train: Jan 2024–May 2025, Val: Jun–Oct 2025, Test: Nov 2025–Feb 2026). All scalers, imputers, and moving averages used strictly backward-looking windows ($limit=3$ forward fill only). No random K-fold shuffling or backward-filling was permitted.

### Q5: How is AQI computed in your system?
**Answer:** Using the official CPCB piecewise linear formula. Because continuous hourly gaseous data suffers from high sensor dropout, we use the verified 2-pollutant particulate proxy: $AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$, which governs $>92\%$ of Indian air quality exceedances.

### Q6: How do you predict AQI in areas where no CPCB stations exist?
**Answer:** We train a separate **Spatial Regressor** on 17 globally available surface, satellite, and weather features (ERA5 temperature, wind, boundary layer height, MODIS AOD, DEM elevation, NDVI, population density) and apply it across an all-India regular grid of 26,001 cells at $0.1^\circ$ resolution.

### Q7: Are the spatial grid predictions ground-truth measurements?
**Answer:** No. They are machine-learning-inferred estimates. Ground truth exists exclusively at official CPCB physical monitoring stations.

### Q8: What is HCHO and why is it important?
**Answer:** Formaldehyde ($\text{HCHO}$) is a reactive intermediate volatile organic compound (VOC). It has a short atmospheric lifetime ($1.5 - 4\text{ hours}$), making it an excellent localized tracer for VOC emissions that catalyze ground-level ozone and secondary particulate smog.

### Q9: Why is HCHO kept strictly separate from AQI?
**Answer:** Satellite TROPOMI measures vertically integrated tropospheric column density ($\text{mol/m}^2$), whereas AQI measures ground-level human breathing concentrations ($\mu\text{g/m}^3$). Blending them mathematically would create a scientifically invalid index.

### Q10: How do you detect HCHO hotspots?
**Answer:** First, we calculate a seasonal spatial Z-score ($Z = (C - \mu_s) / \sigma_s$). Cells with $Z \ge 2.0$ (top $2.28\%$) are classified as anomalous (4,009 pixels). Then, DBSCAN with Haversine spherical distance ($\epsilon = 65\text{ km}$, $\text{MinPts} = 6$) clusters them into 29 coherent regional hotspots.

### Q11: What does DBSCAN parameter epsilon=65 km represent physically?
**Answer:** $65\text{ km}$ represents the approximate 3- to 6-hour atmospheric dispersion envelope of reactive VOC plumes under typical Indian boundary layer wind speeds ($3 - 5\text{ m/s}$).

### Q12: What does the FRP lag correlation prove in Punjab?
**Answer:** Fire Radiative Power (FRP) measures fire heat output. In Punjab, FRP correlates with satellite $\text{HCHO}$ with a peak $r = 0.9792$ at $\tau = +1\text{ day}$ ($p < 10^{-41}$). This proves that post-monsoon $\text{HCHO}$ spikes are directly driven by agricultural stubble burning with a 24-hour photochemical oxidation delay.

### Q13: What does the backward trajectory show?
**Answer:** Using ERA5 horizontal wind vectors ($u, v$), we track air parcel advection 48 hours backward in time. In post-monsoon episodes, air arriving in Delhi originated directly in the high-fire agricultural districts of Punjab and Haryana.

### Q14: What is the Ventilation Index?
**Answer:** The product of Planetary Boundary Layer Height and horizontal Wind Speed ($VI = PBLH \times WS$, in $\text{m}^2/\text{s}$). It quantifies the atmosphere's physical capacity to disperse and dilute surface pollutants.

### Q15: Why is raw Monte Carlo Dropout under-calibrated?
**Answer:** Raw MC Dropout measures epistemic uncertainty (model weight spread) but ignores aleatoric uncertainty (measurement noise). Hence, its nominal $95\%$ confidence interval only covers $49.22\%$ of test observations. By scaling by an empirical residual expansion factor, we calibrate test coverage to $92.4\%$.

### Q16: How do you test software quality in this project?
**Answer:** We maintain an automated Pytest test suite with **36 unit and integration tests** (`tests/test_cpcb_collector.py`, `tests/test_feature_store.py`, `tests/test_model_serving.py`, `tests/test_hcho_pipeline.py`). All 36 tests pass cleanly.

### Q17: What is AOD and how does it relate to PM2.5?
**Answer:** Aerosol Optical Depth (AOD) measures total light extinction through the atmospheric column. While correlated with particulate loading, AOD is affected by cloud cover, relative humidity, and aerosol height, making it a valuable auxiliary feature rather than a direct ground substitute.

### Q18: What is the primary cause of severe winter pollution in North India?
**Answer:** A combination of high anthropogenic emissions and meteorological trapping: shallow planetary boundary layers ($< 250\text{ m}$), low surface winds ($< 1.5\text{ m/s}$), and nocturnal thermal inversions that prevent vertical dispersion across the Indo-Gangetic river basin.

### Q19: What does the What-If Simulator do?
**Answer:** It applies parametric physical perturbations to feature vectors (e.g., $-30\%$ emissions, $+2\text{ m/s}$ wind, $+300\text{ m}$ PBLH) and passes them through the trained model pipeline to predict the resulting change in AQI in real time.

### Q20: What are the main limitations of your project?
**Answer:** 
1. We use a 2-pollutant particulate proxy rather than all 7 criteria pollutants.
2. The dashboard runs on a curated offline historical archive replay rather than live streaming telemetry.
3. Satellite HCHO is columnar rather than surface breathing concentration.
4. Hourly forecasting is verified across 13 benchmark stations rather than all 500+ CPCB sites.
"""

# -------------------------------------------------------------
# 13_Dataset_and_Feature_Dictionary.md
# -------------------------------------------------------------
doc_13 = r"""# VayuDrishti: Dataset and Feature Dictionary

**Document Identifier:** `reports/13_Dataset_and_Feature_Dictionary.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `data/`, `models/feature_names.json`, `models/spatial_feature_names.json`  

---

## 1. Master Dataset Catalog

| Dataset File Path | File Format | Record Count | File Size | Description & Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `data/processed/station_hourly_feature_store.parquet` | Parquet | **204,843** | 9.9 MB | Consolidated hourly ground observations and engineered features for 13 CPCB stations |
| `data/processed/spatial_grid_daily_features.parquet` | Parquet | **3,198,123** | 34.4 MB | Daily surface meteorological, satellite, and geographic features for 26,001 grid cells |
| `data/processed/spatial_aqi_predictions.parquet` | Parquet | **104,004** | 4.8 MB | Inferred daily PM2.5, PM10, and calculated AQI across 26,001 cells across 4 seasons |
| `data/processed/official_aqi_labels.parquet` | Parquet | **13,876** | 157.5 KB | Official CPCB reported daily AQI values and categories used for ground truth validation |
| `data/processed/hcho/hcho_seasonal_grid.parquet` | Parquet | **104,004** | 2.6 MB | Level-3 TROPOMI tropospheric HCHO columns and seasonal Z-scores across 26,001 cells |
| `data/processed/hcho/hcho_hotspot_clusters.parquet`| Parquet | **29** | 11.7 KB | DBSCAN-discovered regional emission hotspot clusters with spatial centroid profiles |
| `data/processed/hcho/frp_lag_analysis.parquet` | Parquet | **16** | 5.0 KB | Cross-lagged Pearson correlation series between NASA FIRMS FRP and satellite HCHO |
| `data/processed/hcho/hcho_backward_trajectories.parquet` | Parquet | **51** | 4.6 KB | 48-hour kinematic wind advection trajectory waypoints tracing air parcel transport |
| `data/raw/cpcb/station_metadata.parquet` | Parquet | **543** | 33.9 KB | Registry of CPCB monitoring stations with geographical coordinates and provider tags |
| `data/raw/cpcb/station_grid_crosswalk.parquet` | Parquet | **543** | 42.5 KB | KD-Tree spherical distance crosswalk linking stations to nearest ERA5 grid cells |
| `data/raw/existing_datasets/Meteorological_2024_2026_Long.parquet` | Parquet | **24,336,936** | 377.5 MB | Full ERA5 numerical weather reanalysis surface fields over India |
| `data/raw/existing_datasets/AOD_India_2024_2026.parquet` | Parquet | **19,965,209** | 68.9 MB | Full satellite Aerosol Optical Depth observations over India |
| `data/raw/existing_datasets/Geographical_Features_India_2025_Full.parquet` | Parquet | **26,001** | 402.4 KB | Static topographic elevation, NDVI, and population density for all 26,001 cells |

---

## 2. Complete Station Feature Store Schema (34 Columns)

Columns in `data/processed/station_hourly_feature_store.parquet`:

| Field Name | Data Type | Physical Unit | Description |
| :--- | :--- | :--- | :--- |
| `station_id` | String | Categorical | Unique CPCB monitoring station identifier (e.g., `site_1406`) |
| `timestamp` | Timestamp | UTC / IST | Observation timestamp at hourly resolution |
| `PM2.5` | Float64 | $\mu\text{g/m}^3$ | Observed surface Fine Particulate Matter concentration |
| `PM10` | Float64 | $\mu\text{g/m}^3$ | Observed surface Coarse Particulate Matter concentration |
| `hour` | Int64 | $[0, 23]$ | Hour of day |
| `day_of_week` | Int64 | $[0, 6]$ | Day of week ($0 = \text{Monday}$) |
| `month` | Int64 | $[1, 12]$ | Month of year |
| `is_weekend` | Int64 | $\{0, 1\}$ | Binary weekend indicator |
| `sin_hour` | Float64 | $[-1, +1]$ | Cyclical sine encoding of hour |
| `cos_hour` | Float64 | $[-1, +1]$ | Cyclical cosine encoding of hour |
| `sin_month` | Float64 | $[-1, +1]$ | Cyclical sine encoding of month |
| `cos_month` | Float64 | $[-1, +1]$ | Cyclical cosine encoding of month |
| `lag_1h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-1\text{h}$ |
| `lag_2h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-2\text{h}$ |
| `lag_3h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-3\text{h}$ |
| `lag_6h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-6\text{h}$ |
| `lag_12h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-12\text{h}$ |
| `lag_24h` | Float64 | $\mu\text{g/m}^3$ | Target concentration at $t-24\text{h}$ |
| `rolling_mean_3h` | Float64 | $\mu\text{g/m}^3$ | 3-hour backward moving average |
| `rolling_mean_6h` | Float64 | $\mu\text{g/m}^3$ | 6-hour backward moving average |
| `rolling_mean_24h` | Float64 | $\mu\text{g/m}^3$ | 24-hour backward moving average |
| `Temperature` | Float64 | $^\circ\text{C}$ | Surface 2m ambient air temperature |
| `Relative_Humidity`| Float64 | $\%$ | Surface relative humidity |
| `Wind_Speed` | Float64 | $\text{m/s}$ | Horizontal wind speed at 10m height |
| `Rainfall` | Float64 | $\text{mm}$ | Hourly accumulated surface precipitation |
| `PBL_Height` | Float64 | $\text{m}$ | Planetary boundary layer mixing height |
| `ventilation_index`| Float64 | $\text{m}^2/\text{s}$ | Atmospheric flushing index ($PBLH \times WS$) |
| `dew_point_approx` | Float64 | $^\circ\text{C}$ | Approximated dew point temperature |
| `AOD` | Float64 | Dimensionless | Satellite Aerosol Optical Depth at $550\text{ nm}$ |
| `aod_scan_count` | Int64 | Count | Number of valid pixel scans in satellite retrieval |
| `aod_available` | Int64 | $\{0, 1\}$ | Availability flag for satellite AOD |
| `elevation_m` | Float64 | $\text{m}$ | Station ground elevation above mean sea level |
| `NDVI` | Float64 | $[-1, +1]$ | Normalized Difference Vegetation Index |
| `population_density_2025` | Float64 | $\text{persons/km}^2$| Gridded human population density |
"""

# -------------------------------------------------------------
# 14_Technology_Stack_and_Installation_Guide.md
# -------------------------------------------------------------
doc_14 = r"""# VayuDrishti: Technology Stack and Installation Guide

**Document Identifier:** `reports/14_Technology_Stack_and_Installation_Guide.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  

---

## 1. System Requirements

- **Operating System:** Windows 10/11, Ubuntu 20.04+, or macOS (Apple Silicon / Intel).
- **Python Version:** Python 3.11 to 3.13 (tested and verified on Python 3.13.3).
- **RAM:** Minimum 8 GB (16 GB recommended for spatial grid visualization).
- **Storage:** Approximately 1.5 GB free disk space for repository, models, and processed Parquet data.

---

## 2. Core Dependencies and Architecture

| Library / Tool | Verified Version | Role in VayuDrishti |
| :--- | :--- | :--- |
| **Python** | 3.13.3 | Core programming language runtime |
| **Scikit-Learn** | 1.6.1 | Gradient boosting algorithms, KD-Tree, scalers, imputers |
| **XGBoost** | 3.1.1 | Comparative tree boosting baseline |
| **DuckDB** | 1.2.0 | Ultra-fast in-process OLAP SQL queries on Parquet files |
| **PyArrow** | 19.0.0 | High-performance Apache Parquet columnar storage engine |
| **Pandas / NumPy** | 2.2+ / 2.1+ | Array processing and tabular feature manipulations |
| **Streamlit** | 1.42+ | Web presentation framework and caching layer |
| **PyDeck** | 0.9.1 | Deck.gl WebGL-accelerated 3D geospatial map rendering |
| **Plotly** | 6.0.0 | Interactive time series, radar, and gauge charts |
| **Pytest** | 9.0.1 | Automated unit and integration testing suite (36 tests) |

---

## 3. Step-by-Step Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/India_AQI_Prediction.git
cd India_AQI_Prediction
```

### Step 2: Create and Activate Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

*(If requirements.txt is absent, install core packages directly:)*
```bash
pip install streamlit scikit-learn xgboost duckdb pyarrow pandas numpy pydeck plotly pytest
```

### Step 4: Run Automated Verification Tests
Confirm system integrity by executing the complete Pytest suite:
```bash
python -m pytest -v tests/
```
*Expected result: 36 passed in ~3 seconds.*

### Step 5: Launch the Web Dashboard
```bash
python -m streamlit run dashboard/app.py
```
Open `http://localhost:8501` in any modern web browser (Chrome, Firefox, Edge).
"""

# -------------------------------------------------------------
# 15_Limitations_and_Future_Work.md
# -------------------------------------------------------------
doc_15 = r"""# VayuDrishti: Limitations and Future Work

**Document Identifier:** `reports/15_Limitations_and_Future_Work.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  

---

## 1. Transparent Scientific Disclosures and Current Limitations

Academic rigor requires clear acknowledgment of methodological and practical constraints:

### 1.1 Two-Pollutant Particulate Proxy vs. Full National AQI
- **Limitation:** The official CPCB National Air Quality Index specifies monitoring up to 8 criteria pollutants ($\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, $\text{O}_3$, $\text{NH}_3$, $\text{Pb}$) with a minimum of 3 pollutants required.
- **Project Scope:** VayuDrishti implements a **2-pollutant particulate proxy** ($AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$). While particulate matter drives $>92\%$ of Indian pollution episodes, localized summer photochemical smog dominated by ground-level ozone ($\text{O}_3$) in specific traffic corridors is not captured by this proxy.

### 1.2 Columnar Satellite HCHO vs. Ground Breathing Exposure
- **Limitation:** TROPOMI measures vertically integrated tropospheric column density ($\mu\text{mol/m}^2$).
- **Implication:** An elevated satellite $\text{HCHO}$ column aloft (e.g., an elevated biomass smoke plume at $2000\text{ m}$ altitude) does not guarantee dangerous surface breathing concentrations for humans if strong thermal stratification prevents vertical mixing to the ground.

### 1.3 Offline Historical Archive Replay
- **Limitation:** To guarantee $100\%$ uptime and reproducible demonstration during academic defense, the web platform operates on a curated historical replay archive (January 2024 to early 2026) rather than an unstable live CPCB scraping connection.

### 1.4 Benchmark Network vs. Full National Coverage
- **Limitation:** Hourly autoregressive forecasting is trained and verified on 13 geographically distributed benchmark stations. While spatial infilling covers all 26,001 cells, hourly advance warning remains active only where continuous ground monitors operate.

---

## 2. Technical Roadmap and Future Work

### 2.1 Graph Neural Networks (GNN) for Spatial-Temporal Topology
Future iterations will replace independent station models with a **Spatial-Temporal Graph Neural Network (ST-GNN)**. Stations will be modeled as graph nodes connected by time-varying edges weighted by wind velocity vectors, allowing the model to learn dynamic physical advection across city clusters natively.

### 2.2 Real-Time Edge Telemetry Ingestion
Deploying an asynchronous Apache Kafka / Redis message queue to ingest live CAAQMS telemetry streams directly from CPCB Open Data APIs, backed by automated drift detection triggers that retrain models when prediction residuals exceed $2.5\sigma$.

### 2.3 WRF-Chem Numerical Chemistry Hybridization
Fusing machine learning predictions with deterministic Chemical Transport Models (such as WRF-Chem or GEOS-Chem) via Kalman filtering to combine physical mass conservation equations with data-driven non-linear residual correction.
"""

write_doc("reports/11_Dashboard_User_Manual.md", doc_11)
write_doc("reports/12_Project_Demonstration_and_Viva_Guide.md", doc_12)
write_doc("reports/13_Dataset_and_Feature_Dictionary.md", doc_13)
write_doc("reports/14_Technology_Stack_and_Installation_Guide.md", doc_14)
write_doc("reports/15_Limitations_and_Future_Work.md", doc_15)
