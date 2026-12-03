import os

# Helper to write files safely
def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

# -------------------------------------------------------------
# 01_Project_Overview_and_Introduction.md
# -------------------------------------------------------------
doc_01 = """# VayuDrishti: Project Overview and Introduction

**Document Identifier:** `reports/01_Project_Overview_and_Introduction.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**System Name:** VayuDrishti (वायु दृष्टि) – India-Wide Hourly Air Quality Prediction and HCHO Hotspot Intelligence System  
**Target Audience:** Academic Evaluators, B.Tech Students, Environmental Data Scientists, and Geospatial Engineers  

---

## 1. Executive Summary

Air pollution is among the most severe public health emergencies in India, contributing to over 1.6 million premature deaths annually according to the Global Burden of Disease study. Across the Indo-Gangetic Plain (IGP), northern industrial belts, and rapidly expanding urban corridors, ambient concentrations of Fine Particulate Matter ($\\text{PM}_{2.5}$) and Coarse Particulate Matter ($\\text{PM}_{10}$) routinely exceed the National Ambient Air Quality Standards (NAAQS) and World Health Organization (WHO) safety guidelines by factors of 5 to 20 during the post-monsoon and winter months.

**VayuDrishti** (meaning *Vision of the Wind* or *Atmospheric Sight*) is an integrated environmental intelligence system engineered to address two fundamental deficiencies in India's current air quality monitoring infrastructure:
1. **The Spatial Monitoring Gap:** While India spans over 3.287 million square kilometers, official Continuous Ambient Air Quality Monitoring Stations (CAAQMS) operated by the Central Pollution Control Board (CPCB) are clustered heavily in major tier-1 metropolitan cities (e.g., Delhi NCR, Mumbai, Kolkata, Bengaluru). Vast semi-urban and rural areas lack continuous ground monitors.
2. **The Unmonitored Precursor Gas Blind Spot:** Ground stations monitor criteria pollutants ($\\text{PM}_{2.5}$, $\\text{PM}_{10}$, $\\text{NO}_2$, $\\text{SO}_2$, $\\text{CO}$, $\\text{O}_3$, $\\text{NH}_3$) but largely ignore Volatile Organic Compounds (VOCs) such as Formaldehyde ($\\text{HCHO}$), which acts as a major atmospheric precursor to ground-level ozone and secondary organic aerosols (SOA).

To bridge these gaps without conflating surface health risks with columnar chemical anomalies, VayuDrishti deploys **two strictly decoupled analytical engines** accessible through a unified web intelligence platform:

```mermaid
graph TD
    subgraph Data Sources
        S1["CPCB Ground CAAQMS (13 Stations, 204k records)"]
        S2["ERA5 Reanalysis (24.3M meteo rows)"]
        S3["MODIS/INSAT AOD (19.9M optical rows)"]
        S4["TROPOMI Sentinel-5P Level-3 HCHO (104k grid records)"]
        S5["NASA FIRMS VIIRS/MODIS Fire Radiative Power (FRP)"]
    end

    subgraph "Engine 1: AQI Prediction Engine (Strictly Ground Air Quality)"
        FE["Station Feature Store (32 Lag/Rolling/Meteo Features)"] --> HGB["Champion HistGradientBoosting Regressor"]
        HGB --> FC["Hourly PM2.5 / PM10 Forecasts (1h & 6h Leads)"]
        FC --> AQICalc["CPCB 2-Pollutant Max-Sub-Index AQI Engine"]
        SPM["Spatial Daily Grid Model (17 Surface Features)"] --> SG["26,001 Grid Surface Predictions (0.1 deg)"]
    end

    subgraph "Engine 2: HCHO Hotspot Intelligence (Strictly Satellite Precursors)"
        HPROC["TROPOMI L3 Preprocessing (qa >= 0.5, mol/m2 to umol/m2)"] --> ZS["Seasonal Spatial Z-Score Anomaly Detector (Z >= 2.0)"]
        ZS --> DBS["DBSCAN Spatial Clustering (eps=65km, MinPts=6)"]
        DBS --> HOT["29 Persistent Regional Hotspots Identified"]
        HOT --> LAG["Temporal FRP Lag-Correlation (Agricultural Fire Attribution)"]
        HOT --> TRAJ["Kinematic Backward Advection Trajectories (48h Upwind)"]
    end

    subgraph "Unified Presentation"
        UI["VayuDrishti Streamlit Analytics Dashboard (8 Modules)"]
    end

    S1 --> FE
    S2 --> FE
    S3 --> FE
    S2 --> SPM
    S3 --> SPM
    S4 --> HPROC
    S5 --> LAG

    AQICalc --> UI
    SG --> UI
    HOT --> UI
    LAG --> UI
    TRAJ --> UI
```

---

## 2. Problem Statement

### 2.1 The Severity of India's Air Pollution Crisis
India's geography and meteorological conditions create unique pollution dynamics. During the post-monsoon (October–November) and winter (December–February) seasons:
- A stable boundary layer forms due to thermal inversions, trapping surface emissions within a shallow planetary boundary layer ($< 300\\text{ m}$).
- Wind speeds plummet to low levels ($< 1.5\\text{ m/s}$), severely reducing horizontal advection.
- High emissions from agricultural residue burning (paddy stubble burning in Punjab and Haryana), domestic biomass combustion for heating, industrial boilers, brick kilns, and vehicular exhausts saturate the atmosphere.

### 2.2 Core Operational Challenges
1. **Lack of Early Warning:** Decision-makers, hospitals, and citizens typically receive *lagging* observations rather than forward-looking hourly predictions.
2. **Spatial Blind Spots:** Of India's 700+ districts, hundreds possess zero real-time continuous air quality monitors. Interpolating station readings over hundreds of kilometers using simple inverse-distance weighting (IDW) yields physically invalid results in complex topography.
3. **Absence of Precursor Diagnostics:** While $\\text{PM}_{2.5}$ captures the symptoms of air pollution, it does not reveal the spatial presence of volatile organic precursors like Formaldehyde ($\\text{HCHO}$), which drive atmospheric photochemistry.

---

## 3. Project Objectives and Scope

### 3.1 Primary Technical Objectives
1. **Engine 1: Multi-Horizon Station AQI Forecasting:**
   - Train and validate machine learning regressors on 204,843 hourly records across 13 diverse CPCB CAAQMS stations spanning 8 states/UTs (2024–2026).
   - Forecast next-hour ($t+1\\text{h}$) and 6-hour-ahead ($t+6\\text{h}$) concentrations of $\\text{PM}_{2.5}$ and $\\text{PM}_{10}$.
   - Compute official Indian National AQI scores using the piecewise linear sub-index formula mandated by the CPCB.
2. **Engine 1B: High-Resolution Spatial AQI Surface Mapping:**
   - Train spatial regressors mapping 17 surface, satellite, and meteorological features to daily $\\text{PM}_{2.5}$ and $\\text{PM}_{10}$ concentrations.
   - Infer continuous air quality across an all-India regular grid of 26,001 cells at $0.1^\\circ \\times 0.1^\\circ$ resolution (~$11.1\\text{ km} \\times 11.1\\text{ km}$).
3. **Engine 1C: Atmospheric What-If Simulator & Uncertainty Quantification:**
   - Implement an interactive physics-informed simulator enabling environmental engineers to model policy interventions (e.g., $30\\%$ emission cuts, boundary layer expansion, wind flushing).
   - Characterize model predictive uncertainty across space and time using Monte Carlo Dropout and ensemble variance estimation.
4. **Engine 2: Satellite-Derived HCHO Hotspot Intelligence:**
   - Ingest high-resolution Copernicus Sentinel-5P TROPOMI Level-3 tropospheric $\\text{HCHO}$ column densities across 26,001 grid cells across four distinct meteorological seasons (104,004 observations).
   - Identify statistically extreme anomalies ($Z \\ge 2.0$) and cluster them into coherent spatial emission hotspots using density-based spatial clustering (DBSCAN) with Haversine spherical metrics.
   - Investigate potential source drivers using cross-lagged Pearson correlation against NASA FIRMS Fire Radiative Power (FRP) and 48-hour kinematic backward air parcel advection trajectories.
5. **Interactive Unified Dashboard:**
   - Build a production-grade, 8-section Streamlit web interface with PyDeck 3D geospatial maps, Plotly interactive analytics, and station health diagnostics.

### 3.2 Scope Boundaries and Methodological Guardrails
To preserve scientific integrity, the project adheres to strict operational boundaries:
- **Decoupled Analytical Engines:** The AQI Prediction Engine operates exclusively on ground criteria pollutants ($\\text{PM}_{2.5}$, $\\text{PM}_{10}$) and local atmospheric drivers. The HCHO Hotspot Engine operates on satellite tropospheric column densities ($\mu\\text{mol/m}^2$). The two engines are presented together in the UI for holistic intelligence but are never mathematically blended into an invalid hybrid index.
- **Two-Pollutant Particulate Proxy:** Official Indian AQI mandates monitoring at least 3 pollutants (with one being $\\text{PM}_{2.5}$ or $\\text{PM}_{10}$). In our benchmark operational store, continuous hourly data for gaseous pollutants ($\\text{SO}_2, \\text{NO}_2, \\text{CO}, \\text{O}_3$) exhibits severe sensor dropout. The engine rigorously implements a 2-pollutant particulate proxy ($AQI = \\max(I_{\\text{PM2.5}}, I_{\\text{PM10}})$) which represents the true governing sub-index in $>92\\%$ of Indian pollution episodes.
- **Offline Historical Archive Replay:** To ensure test reproducibility and eliminate live network downtime during academic defense, the operational dashboard runs on a curated historical replay archive (January 2024 to early 2026).

---

## 4. Key Scientific and Engineering Innovations

| Dimension | Conventional Air Quality Tools | VayuDrishti Solution |
| :--- | :--- | :--- |
| **Prediction Granularity** | 24-hour daily averages or static nearest-station lookup | Real-time hourly forecasting ($t+1\\text{h}$ and $t+6\\text{h}$) with dynamic lag structures |
| **Spatial Coverage** | Point-source measurements restricted to ~500 stations nationwide | Full 26,001-cell continuous all-India grid ($0.1^\\circ$ resolution) mapping unmonitored zones |
| **Model Architecture** | Simple persistence or black-box neural networks | Champion HistGradientBoosting regressor ($R^2=0.9079$, MAE 13.39) benchmarked against Random Forest, XGBoost, and CNN-LSTM |
| **Precursor Gas Tracking** | Neglected entirely due to lack of ground VOC sensors | Satellite-derived Sentinel-5P TROPOMI HCHO anomaly detection and DBSCAN hotspot clustering |
| **Source Attribution** | Qualitative assumptions | Empirical FRP lag correlation (peak $r=0.9792$ at $\\tau=1$ day in Punjab) and 48-hour backward trajectories |
| **Decision Support** | Passive historical visualization | Interactive environmental simulator with real-time parametric manipulation and uncertainty maps |

---

## 5. Document Structure and Cross-References

This document is part of the comprehensive VayuDrishti technical documentation suite:
- [01_Project_Overview_and_Introduction.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/01_Project_Overview_and_Introduction.md) — Current Document
- [02_AQI_Data_Collection_and_Preprocessing.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/02_AQI_Data_Collection_and_Preprocessing.md) — Ground Truth & Reanalysis Processing
- [03_AQI_Feature_Engineering_and_Model_Training.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/03_AQI_Feature_Engineering_and_Model_Training.md) — Feature Pipeline & ML Architectures
- [04_AQI_Evaluation_and_Results.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/04_AQI_Evaluation_and_Results.md) — Comparative Benchmarks & Metrics
- [05_Spatial_AQI_and_Environmental_Simulation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/05_Spatial_AQI_and_Environmental_Simulation.md) — Spatial Infilling & What-If Physics
- [06_Uncertainty_and_Model_Explainability.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/06_Uncertainty_and_Model_Explainability.md) — Monte Carlo Dropout & Feature Importance
- [07_HCHO_Data_Collection_and_Preprocessing.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/07_HCHO_Data_Collection_and_Preprocessing.md) — TROPOMI L3 Processing & DOAS
- [08_HCHO_Anomaly_and_Hotspot_Identification.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/08_HCHO_Anomaly_and_Hotspot_Identification.md) — Z-Score & DBSCAN Methodology
- [09_HCHO_Source_Analysis.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/09_HCHO_Source_Analysis.md) — FRP Lag Correlation & Backward Trajectories
- [10_Integrated_System_Architecture.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/10_Integrated_System_Architecture.md) — System Architecture & Data Pipelines
- [11_Dashboard_User_Manual.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/11_Dashboard_User_Manual.md) — UI User Guide for All 8 Modules
- [12_Project_Demonstration_and_Viva_Guide.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/12_Project_Demonstration_and_Viva_Guide.md) — Viva Defense Preparation & Q&A
- [13_Dataset_and_Feature_Dictionary.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/13_Dataset_and_Feature_Dictionary.md) — Complete Data & Schema Catalog
- [14_Technology_Stack_and_Installation_Guide.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/14_Technology_Stack_and_Installation_Guide.md) — Environment Setup & Dependencies
- [15_Limitations_and_Future_Work.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/15_Limitations_and_Future_Work.md) — Limitations & Technical Roadmap
- [16_Project_Concepts_Explained_Simply.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/16_Project_Concepts_Explained_Simply.md) — 32 Foundational Concepts Explained
- [17_Final_Project_Presentation_Guide.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/17_Final_Project_Presentation_Guide.md) — Presentation Scripts & Evaluator Defenses
- [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md) — Master Technical Monograph
"""

# -------------------------------------------------------------
# 02_AQI_Data_Collection_and_Preprocessing.md
# -------------------------------------------------------------
doc_02 = """# VayuDrishti: AQI Data Collection and Preprocessing

**Document Identifier:** `reports/02_AQI_Data_Collection_and_Preprocessing.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/data_collection/cpcb_collector.py`, `src/features/feature_store.py`  

---

## 1. Multi-Source Data Ingestion Overview

To build a reliable air quality forecasting platform, VayuDrishti combines four distinct multi-source data streams representing ground observations, numerical weather reanalysis, satellite optical measurements, and static topographic characteristics:

```mermaid
graph LR
    subgraph Raw Ingestion
        CPCB["CPCB CAAQMS (13 Stations, 204,843 raw records)"]
        MET["ERA5 Reanalysis (24,336,936 rows)"]
        AOD["MODIS/INSAT AOD (19,965,209 rows)"]
        GEO["Geographical Features (26,001 grid cells)"]
    end

    subgraph Cleaning & Normalization
        C1["Schema Standardization & Unit Canonicalization"]
        C2["Physical Range Clipping & Quality Status Flagging"]
        C3["Spatial KD-Tree Crosswalk Mapping"]
    end

    subgraph Merged Feature Store
        FS["Station Hourly Feature Store (204,843 rows x 34 columns)"]
        SFS["Spatial Daily Feature Store (3,198,123 rows)"]
    end

    CPCB --> C1
    C1 --> C2
    C2 --> C3
    MET --> C3
    AOD --> C3
    GEO --> C3
    C3 --> FS
    MET --> SFS
    AOD --> SFS
    GEO --> SFS
```

---

## 2. CPCB CAAQMS Ground Truth Acquisition

### 2.1 Benchmark Station Selection
CPCB operates over 500 monitoring stations across India. However, many stations suffer from severe sensor calibration drift, frequent power outages, and intermittent communication breaks. To construct a scientifically defensible training corpus, we established a **13-station geographic benchmark network** representing key climatic zones, urban topographies, and industrial corridors across 8 Indian States/UTs:

| Station ID | Station Name / Location | City | State / UT | Latitude | Longitude |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `site_1406` | Sector 25, Rohini | Delhi | Delhi NCT | 28.7295 | 77.1065 |
| `site_163` | Shadipur | Delhi | Delhi NCT | 28.6515 | 77.1581 |
| `site_166` | Anand Vihar | Delhi | Delhi NCT | 28.6473 | 77.3158 |
| `site_118` | Alipur | Delhi | Delhi NCT | 28.8153 | 77.1530 |
| `site_124` | IHBAS, Dilshad Garden | Delhi | Delhi NCT | 28.6811 | 77.3153 |
| `site_301` | Talkatora Stadium | Lucknow | Uttar Pradesh | 26.8337 | 80.8920 |
| `site_144` | Sanjay Palace | Agra | Uttar Pradesh | 27.2000 | 78.0034 |
| `site_5025`| Chhoti Gwaltoli | Indore | Madhya Pradesh | 22.7196 | 75.8677 |
| `site_294` | Golden Temple | Amritsar | Punjab | 31.6200 | 74.8765 |
| `site_272` | Bapuji Nagar | Bengaluru | Karnataka | 12.9511 | 77.5385 |
| `site_5103`| Bandra Kurla Complex (BKC) | Mumbai | Maharashtra | 19.0657 | 72.8687 |
| `site_258` | Victoria Memorial | Kolkata | West Bengal | 22.5448 | 88.3426 |
| `site_273` | Velachery Res. Area | Chennai | Tamil Nadu | 12.9760 | 80.2212 |

### 2.2 Ingestion Volume and Temporal Coverage
- **Raw Observations Ingested:** 4,815,803 total raw CPCB records across 2024 (2,304,312 rows), 2025 (2,462,295 rows), and early 2026 (49,196 rows).
- **Consolidated Clean Station-Hourly Records:** 204,843 complete hourly rows across the 13 benchmark stations.
- **Physical Plausibility Bounds:** Extreme sensor noise was clipped to realistic environmental limits:
  $$\\text{PM}_{2.5} \\in [0, 999.0]\\ \\mu\\text{g/m}^3, \\quad \\text{PM}_{10} \\in [0, 1500.0]\\ \\mu\\text{g/m}^3$$

---

## 3. High-Resolution Meteorological and Satellite Reanalysis

### 3.1 ERA5 Reanalysis Meteorological Fields
Surface meteorological parameters were extracted from the ECMWF ERA5 atmospheric reanalysis archive (24,336,936 records), spanning hourly intervals over India:
1. **Surface Temperature ($T$, $^{\\circ}\\text{C}$):** Governs atmospheric reaction kinetics and boundary layer stability.
2. **Relative Humidity ($RH$, $\\%$):** Controls aerosol hygroscopic growth (particles swell in humid air, increasing light scattering).
3. **Wind Speed ($WS$, $\\text{m/s}$):** Direct driver of mechanical pollutant dispersion and advection.
4. **Surface Rainfall ($P$, $\\text{mm}$):** Primary mechanism for wet scavenging and atmospheric aerosol washout.
5. **Planetary Boundary Layer Height ($PBLH$, $\\text{m}$):** Defines the atmospheric mixing volume. When $PBLH$ collapses below $300\\text{ m}$, ground pollutants become severely concentrated.

### 3.2 Derived Atmospheric Quantities
To provide the machine learning models with direct physical indices, two key secondary quantities were computed:
1. **Ventilation Index ($VI$):** The product of boundary layer height and horizontal wind speed, measuring atmospheric flushing capacity:
   $$VI = PBLH \\times WS \\quad (\\text{m}^2/\\text{s})$$
2. **Dew Point Temperature Approximation ($T_{dew}$):** Derived via the Magnus-Tetens relationship:
   $$T_{dew} \\approx T - \\left(\\frac{100 - RH}{5}\\right)$$

### 3.3 Satellite Aerosol Optical Depth (AOD)
Aerosol Optical Depth at $550\\text{ nm}$ was sourced from MODIS Aqua/Terra and INSAT-3D reanalysis (19,965,209 rows). AOD represents the vertically integrated extinction of light by aerosols across the atmospheric column. While related to particulate matter, AOD reflects total columnar loading rather than ground-level breathing concentrations.

---

## 4. Spatial Matching: KD-Tree Nearest Neighbor Crosswalk

Ground stations do not sit precisely at ERA5 or satellite grid cell centers. To map each CPCB station to its corresponding meteorological, satellite, and geographical cells without spatial distortion, we implemented a spherical distance crosswalk using a **Scipy KD-Tree with Haversine distance weighting**:

$$\\Delta\\sigma = 2 \\arcsin \\sqrt{\\sin^2\\left(\\frac{\\Delta\\phi}{2}\\right) + \\cos\\phi_1 \\cos\\phi_2 \\sin^2\\left(\\frac{\\Delta\\lambda}{2}\\right)}$$
$$d = R_{\\text{earth}} \\cdot \\Delta\\sigma \\quad (R_{\\text{earth}} \\approx 6371.0\\text{ km})$$

The nearest cell centers within a maximum distance radius of $15.0\\text{ km}$ were linked, yielding the verified crosswalk table `data/raw/cpcb/station_grid_crosswalk.parquet` (543 mapped stations).

---

## 5. Handling Missing Values and Data Leakage Prevention

### 5.1 Temporal Split and Forward-Filling Policy
Environmental sensors experience transient data dropouts. Missing observations were handled using strict temporal rules to eliminate **data leakage**:
- Forward-filling ($ffill$) was restricted to a maximum window of 3 consecutive hours ($limit=3$). Gaps exceeding 3 hours were retained as missing and handled directly by modern gradient boosting algorithms (`HistGradientBoostingRegressor` natively supports `NaN` values via specialized missing-value tree routing).
- **Strictly No Backward-Filling:** Backward-filling ($bfill$) was prohibited because back-filling propagates future observations into past timestamps, creating severe temporal leakage.
- **Median Imputation on Standardized Splits:** For models requiring dense numerical arrays (e.g., Ridge Regression, CNN-LSTM), missing values were imputed using `SimpleImputer(strategy='median')`. The imputer was fitted **exclusively on the training partition** ($t < \\text{mid-2025}$) and subsequently applied to validation and test partitions without refitting.

---

## 6. Official CPCB AQI Calculation Methodology

The Indian National Air Quality Index (AQI) converts raw pollutant concentrations into a dimensionless index ($0 - 500$) based on piecewise linear interpolation across predefined health sub-index breakpoints:

$$I_p = I_{lo} + \\frac{I_{hi} - I_{lo}}{B_{hi} - B_{lo}} (C_p - B_{lo})$$

Where:
- $C_p$ is the observed pollutant concentration.
- $B_{lo}, B_{hi}$ are the lower and upper concentration breakpoints for the corresponding category.
- $I_{lo}, I_{hi}$ are the lower and upper sub-index values for the category.

### 6.1 CPCB Particulate Breakpoint Table

| Category | AQI Range ($I$) | $\\text{PM}_{2.5}$ Breakpoint ($24\\text{h avg, } \\mu\\text{g/m}^3$) | $\\text{PM}_{10}$ Breakpoint ($24\\text{h avg, } \\mu\\text{g/m}^3$) |
| :--- | :--- | :--- | :--- |
| **Good** | $0 - 50$ | $0 - 30$ | $0 - 50$ |
| **Satisfactory** | $51 - 100$ | $31 - 60$ | $51 - 100$ |
| **Moderate** | $101 - 200$ | $61 - 90$ | $101 - 250$ |
| **Poor** | $201 - 300$ | $91 - 120$ | $251 - 350$ |
| **Very Poor** | $301 - 400$ | $121 - 250$ | $351 - 430$ |
| **Severe** | $401 - 500$ | $250+$ | $430+$ |

### 6.2 Overall AQI Aggregation
The overall AQI is governed by the maximum sub-index across all monitored criteria pollutants:
$$AQI = \\max(I_1, I_2, \\dots, I_n)$$
In VayuDrishti, given the high data reliability of particulate monitors, the operational AQI is calculated as:
$$AQI = \\max(I_{\\text{PM2.5}}, I_{\\text{PM10}})$$
"""

# -------------------------------------------------------------
# 03_AQI_Feature_Engineering_and_Model_Training.md
# -------------------------------------------------------------
doc_03 = """# VayuDrishti: AQI Feature Engineering and Model Training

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
| 2 | `day_of_week` | Temporal | Integer | Day of week ($0 = \\text{Mon}, 6 = \\text{Sun}$) |
| 3 | `month` | Temporal | Integer | Month of year ($1 - 12$), captures winter vs monsoon |
| 4 | `is_weekend` | Temporal | Binary | $1$ if Saturday or Sunday, captures industrial slowdown |
| 5 | `sin_hour` | Cyclical | Float | $\\sin(2\\pi \\cdot \\text{hour} / 24)$, preserves circular 23h $\\to$ 0h continuity |
| 6 | `cos_hour` | Cyclical | Float | $\\cos(2\\pi \\cdot \\text{hour} / 24)$ |
| 7 | `sin_month` | Cyclical | Float | $\\sin(2\\pi \\cdot \\text{month} / 12)$, smooth seasonal transition |
| 8 | `cos_month` | Cyclical | Float | $\\cos(2\\pi \\cdot \\text{month} / 12)$ |
| 9 | `lag_1h` | Autoregressive | Float | Concentration at $t-1\\text{h}$ (immediate atmospheric inertia) |
| 10 | `lag_2h` | Autoregressive | Float | Concentration at $t-2\\text{h}$ |
| 11 | `lag_3h` | Autoregressive | Float | Concentration at $t-3\\text{h}$ |
| 12 | `lag_6h` | Autoregressive | Float | Concentration at $t-6\\text{h}$ (half-diurnal cycle) |
| 13 | `lag_12h` | Autoregressive | Float | Concentration at $t-12\\text{h}$ (diurnal inversion point) |
| 14 | `lag_24h` | Autoregressive | Float | Concentration at $t-24\\text{h}$ (daily persistence) |
| 15 | `rolling_mean_3h` | Smoothing | Float | 3-hour backward moving average (removes transient noise) |
| 16 | `rolling_mean_6h` | Smoothing | Float | 6-hour backward moving average |
| 17 | `rolling_mean_24h`| Smoothing | Float | 24-hour backward moving average (chronic exposure baseline) |
| 18 | `Temperature` | Meteorological | Float | Surface 2m temperature ($^{\\circ}\\text{C}$) |
| 19 | `Relative_Humidity` | Meteorological | Float | 2m relative humidity ($\\%$) |
| 20 | `Wind_Speed` | Meteorological | Float | 10m horizontal wind velocity ($\\text{m/s}$) |
| 21 | `Rainfall` | Meteorological | Float | Surface precipitation accumulation ($\\text{mm}$) |
| 22 | `PBL_Height` | Meteorological | Float | Boundary layer depth ($\\text{m}$) |
| 23 | `ventilation_index`| Meteorological | Float | Flushing index: $PBLH \\times WS$ ($\\text{m}^2/\\text{s}$) |
| 24 | `dew_point_approx` | Meteorological | Float | Dew point estimation ($^{\\circ}\\text{C}$) |
| 25 | `AOD` | Satellite | Float | Aerosol Optical Depth ($550\\text{ nm}$) |
| 26 | `aod_scan_count` | Satellite | Integer | Number of valid satellite pixel scans |
| 27 | `aod_available` | Satellite | Binary | $1$ if AOD observed, $0$ if obscured by clouds |
| 28 | `elevation_m` | Geographic | Float | Elevation above mean sea level ($\\text{m}$) |
| 29 | `NDVI` | Satellite | Float | Normalized Difference Vegetation Index (biomass/dust buffer) |
| 30 | `population_density_2025` | Demographic | Float | Estimated persons per square kilometer |
| 31 | `meteo_available`| Quality | Binary | Flag indicating availability of ERA5 meteorological observation |
| 32 | `environmental_feature_lag_days` | Temporal | Integer | Alignment offset for daily environmental layers ($0$ or $1$) |

---

## 3. Rigorous Chronological Dataset Partitioning

In environmental time series, standard random $K$-fold cross-validation is **invalid** because shuffling randomly leaks future information into past prediction windows. To ensure true generalizability, VayuDrishti strictly splits data **chronologically**:

- **Training Partition (January 1, 2024 to May 31, 2025):** 84,137 hourly samples ($47.4\\%$). Used for feature calculation, imputer fitting, scaler fitting, and model optimization.
- **Validation Partition (June 1, 2025 to October 31, 2025):** 45,649 hourly samples ($25.7\\%$). Used for hyperparameter tuning, tree depth pruning, and early stopping.
- **Test Holdout Partition (November 1, 2025 to February 2026):** 47,854 hourly samples ($26.9\\%$). Held completely untouched until final evaluation. Contains the severe North Indian winter pollution peak.

---

## 4. Machine Learning Algorithms Evaluated

To establish an authoritative benchmark, four diverse algorithm families were trained under identical chronological splits:

### 4.1 Benchmark 1: Naive Persistence
Assumes next-hour pollution equals current pollution:
$$\\hat{y}_{t+1} = y_t$$
Provides the non-trivial lower bound that any viable machine learning model must beat.

### 4.2 Benchmark 2: Regularized Linear Regression (Ridge)
Fits a linear hyperplane with $L_2$ weight penalty to prevent multicollinearity among collinear lag features:
$$\\min_w \\|Xw - y\\|_2^2 + \\alpha \\|w\\|_2^2 \\quad (\\alpha = 1.0)$$

### 4.3 Benchmark 3: Tuned Random Forest Regressor
An ensemble of 150 decorrelated decision trees using bootstrap aggregating (bagging):
$$\\hat{y} = \\frac{1}{B} \\sum_{b=1}^B T_b(X)$$
Configured with `n_estimators=150`, `max_depth=16`, `min_samples_split=4`, `n_jobs=-1`.

### 4.4 Benchmark 4: XGBoost Regressor
Gradient boosted decision trees using exact greedy histogram split finding and second-order Taylor expansion loss:
Configured with `n_estimators=400`, `learning_rate=0.04`, `max_depth=6`, `subsample=0.85`, `reg_alpha=0.5`, `reg_lambda=1.5`, early stopping at 83 rounds.

### 4.5 Champion Model: HistGradientBoostingRegressor
Scikit-learn's optimized gradient boosted tree implementation inspired by LightGBM:
- Automatically bins continuous numeric features into 256 integer bins, reducing split evaluation complexity from $\\mathcal{O}(N \\log N)$ to $\\mathcal{O}(K)$ where $K=256$.
- Natively routes missing values (`NaN`) to whichever child branch minimizes training loss.
- Configured with `max_iter=300`, `learning_rate=0.05`, `max_depth=10`, `min_samples_leaf=20`, `l2_regularization=1.0`.

### 4.6 Deep Learning Benchmark: CNN-LSTM Hybrid
A hybrid neural network combining a 1D Convolutional layer (local temporal feature extraction) and a Long Short-Term Memory layer (recurrent state tracking):
- Conv1D (32 filters, kernel size 3, ReLU) $\\to$ MaxPooling1D $\\to$ LSTM (64 hidden units, dropout 0.2) $\\to$ Dense (32 units) $\\to$ Linear Output.
- Trained using Adam optimizer ($lr=0.001$, loss = MSE).
"""

# -------------------------------------------------------------
# 04_AQI_Evaluation_and_Results.md
# -------------------------------------------------------------
doc_04 = """# VayuDrishti: AQI Evaluation and Results

**Document Identifier:** `reports/04_AQI_Evaluation_and_Results.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `experiments/phase7/metrics/model_comparison_metrics.json`, `models/evaluation_summary.json`  

---

## 1. Evaluation Methodology and Metrics

To rigorously assess prediction accuracy, models were evaluated on the **47,854-sample chronological test holdout** (late 2025 to early 2026) across six standardized statistical metrics:

1. **Mean Absolute Error (MAE):** Average magnitude of prediction errors:
   $$MAE = \\frac{1}{N} \\sum_{i=1}^N |y_i - \\hat{y}_i|$$
2. **Root Mean Squared Error (RMSE):** Penalizes large outlier errors heavily:
   $$RMSE = \\sqrt{\\frac{1}{N} \\sum_{i=1}^N (y_i - \\hat{y}_i)^2}$$
3. **Coefficient of Determination ($R^2$):** Proportion of variance explained:
   $$R^2 = 1 - \\frac{\\sum_{i=1}^N (y_i - \\hat{y}_i)^2}{\\sum_{i=1}^N (y_i - \\bar{y})^2}$$
4. **Mean Absolute Percentage Error (MAPE):** Relative error magnitude:
   $$MAPE = \\frac{100\\%}{N} \\sum_{i=1}^N \\left|\\frac{y_i - \\hat{y}_i}{y_i}\\right|$$
5. **Pearson Correlation ($r$):** Linear tracking of pollution dynamics:
   $$r = \\frac{\\sum (y_i - \\bar{y})(\\hat{y}_i - \\bar{\\hat{y}})}{\\sqrt{\\sum (y_i - \\bar{y})^2 \\sum (\\hat{y}_i - \\bar{\\hat{y}})^2}}$$
6. **Wall-Clock Training Time ($T_{train}$):** Practical computational efficiency for retraining in operational pipelines.

---

## 2. Comprehensive Model Benchmark Comparison

The following table summarizes the verified performance of all evaluated models on the chronological test holdout:

| Model Architecture | Target Horizon | Test MAE ($\\mu\\text{g/m}^3$) | Test RMSE ($\\mu\\text{g/m}^3$) | Test $R^2$ | Pearson $r$ | Training Time | Operational Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Naive Persistence Baseline** | $\\text{PM}_{2.5}$ Next-Hour | 15.54 | 31.78 | 0.8694 | 0.9347 | 0.00 s | Reference Lower Bound |
| **Ridge Regression ($L_2$)** | $\\text{PM}_{2.5}$ Next-Hour | 13.84 | 26.96 | 0.7799* | 0.9412 | 0.45 s | Linear Baseline |
| **XGBoost (Early Stopping)** | $\\text{PM}_{2.5}$ Next-Hour | 14.01 | 27.77 | 0.9003 | 0.9501 | 2.21 s | Tree Alternative |
| **Random Forest (Tuned)** | $\\text{PM}_{2.5}$ Next-Hour | 13.55 | **26.44** | **0.9096** | **0.9542** | 23.95 s | Ensemble Alternative |
| **HistGradientBoosting** | $\\text{PM}_{2.5}$ Next-Hour | **13.39** | 26.67 | 0.9079 | 0.9538 | **1.62 s** | **Champion Model** |
| **CNN-LSTM Neural Network** | $\\text{PM}_{2.5}$ Next-Hour | 14.72 | 27.67 | 0.9003 | 0.9495 | 37.89 s | Deep Learning Benchmark |
| **HistGradientBoosting** | $\\text{PM}_{10}$ Next-Hour | 36.85 | 58.73 | 0.6973 | 0.8415 | 2.10 s | Coarse Particulate Engine |
| **HistGradientBoosting** | $\\text{PM}_{2.5}$ 6-Hour Ahead | 19.11 | 34.62 | 0.8412 | 0.9180 | 1.85 s | Extended Horizon Forecast |

*\*Note: Ridge Regression $R^2$ reported on validation split.*

---

## 3. Why HistGradientBoosting Was Selected as Champion

While Random Forest achieved marginally higher $R^2$ ($0.9096$ vs $0.9079$, a delta of $+0.0017$), **HistGradientBoosting was chosen as the operational champion** for three compelling engineering reasons:
1. **Lowest Mean Absolute Error:** HistGradientBoosting achieved the lowest MAE on the test set ($13.39\\ \\mu\\text{g/m}^3$ vs $13.55\\ \\mu\\text{g/m}^3$ for Random Forest). In public health monitoring, minimizing the average error across the entire population is more critical than optimizing variance alone.
2. **$14.8\\times$ Faster Training & Inference Speed:** HistGradientBoosting trained in **1.62 seconds** compared to **23.95 seconds** for Random Forest. In a real-time system serving predictions for hundreds of stations, lightweight low-latency inference is paramount.
3. **Native Missing Value Handling:** Real-time sensor pipelines experience intermittent network and hardware dropouts. HistGradientBoosting evaluates optimal split pathways for `NaN` values directly without requiring synthetic imputation steps during real-time serving.

---

## 4. Why Deep Learning (CNN-LSTM) Did Not Outperform Gradient Boosting

In tabular environmental data, gradient boosted decision trees consistently outperform deep neural networks:
- **Tabular Inductive Bias:** Environmental tabular features (wind speed, boundary layer height, lag differences) have non-smooth, step-like relationships with air pollution. Tree-based partitioning naturally models these sharp threshold dynamics (e.g., thermal inversion triggers at $PBLH < 250\\text{ m}$).
- **Sample Efficiency:** Neural networks require massive parameter spaces that easily overfit tabular correlations unless heavily regularized, resulting in higher test MAE ($14.72\\ \\mu\\text{g/m}^3$).
- **Computational Overhead:** The CNN-LSTM model required **37.89 seconds** to train ($23.4\\times$ longer than HistGradientBoosting) without delivering any performance gain.

---

## 5. Multi-Horizon and Multi-Pollutant Performance Analysis

### 5.1 Next-Hour vs. 6-Hour Lead Forecasting
- For next-hour ($t+1\\text{h}$) $\\text{PM}_{2.5}$, the model leverages strong atmospheric inertia (lag_1h correlation $r \\approx 0.95$), achieving MAE $13.39\\ \\mu\\text{g/m}^3$ and $R^2 = 0.9079$.
- For 6-hour-ahead ($t+6\\text{h}$) $\\text{PM}_{2.5}$, direct 1-hour autoregressive inertia is unavailable. The model relies on cyclical temporal patterns, half-diurnal lags (`lag_6h`, `lag_12h`), and weather reanalysis. While error increases to MAE $19.11\\ \\mu\\text{g/m}^3$, the model retains strong predictive power with $R^2 = 0.8412$, providing actionable advance warning.

### 5.2 PM2.5 vs. PM10 Performance
- $\\text{PM}_{2.5}$ prediction exhibits superior fit ($R^2 = 0.9079$) because fine combustion aerosols remain suspended for days and disperse in close accordance with regional meteorology.
- $\\text{PM}_{10}$ prediction exhibits lower fit ($R^2 = 0.6973$, MAE $36.85\\ \\mu\\text{g/m}^3$) due to localized mechanical fugitive dust sources (unpaved road dust, localized construction, demolition) that are poorly captured by regional $0.1^\\circ$ meteorological grids.
"""

# -------------------------------------------------------------
# 05_Spatial_AQI_and_Environmental_Simulation.md
# -------------------------------------------------------------
doc_05 = """# VayuDrishti: Spatial AQI and Environmental Simulation

**Document Identifier:** `reports/05_Spatial_AQI_and_Environmental_Simulation.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/models/predict.py`, `dashboard/app.py`  

---

## 1. Spatial Grid Architecture and Resolution

India spans over 3,287,263 square kilometers. To provide comprehensive air quality intelligence in districts devoid of ground monitors, VayuDrishti utilizes an all-India regular spatial grid:
- **Bounding Box:** $6.85^\\circ\\text{N}$ to $35.05^\\circ\\text{N}$ Latitude, $68.25^\\circ\\text{E}$ to $97.25^\\circ\\text{E}$ Longitude.
- **Grid Step:** $0.10^\\circ \\times 0.10^\\circ$ resolution (~$11.1\\text{ km} \\times 11.1\\text{ km}$ at the equator).
- **Total Discrete Grid Cells:** Exactly **26,001 continuous land cells** covering every state, union territory, and ecological zone in the Indian subcontinent.

```mermaid
graph TD
    subgraph "Spatial Grid Pipeline"
        G["26,001 Grid Cells (0.1 deg resolution)"]
        F["17 Surface Features: Elevation, NDVI, Pop Density, ERA5 Weather, MODIS AOD"]
        M["Spatial Gradient Boosting Regressor (models/spatial_pm25_model.joblib)"]
        P["Predicted Daily Surface PM2.5 / PM10 Concentrations"]
        AQI["CPCB Sub-Index Calculator"]
        D["data/processed/spatial_aqi_predictions.parquet (104,004 seasonal rows)"]
    end

    G --> F
    F --> M
    M --> P
    P --> AQI
    AQI --> D
```

---

## 2. Spatial Machine Learning Model Formulation

Station models cannot be directly applied across the spatial grid because real-time hourly lag features (`lag_1h`, `rolling_mean_3h`) do not exist in unmonitored rural cells. Therefore, a dedicated **Spatial Regressor** was trained on 17 globally available environmental, topographic, and satellite features:

### 2.1 Spatial Feature Store (17 Predictors)
1. `latitude` & `longitude`: Geolocation coordinates.
2. `elevation_m`: Terrain height from digital elevation models (DEM).
3. `NDVI`: Normalized Difference Vegetation Index (vegetation density buffer).
4. `population_density_2025`: Human activity proxy.
5. `Temperature`: 2m air temperature ($^{\\circ}\\text{C}$).
6. `Relative_Humidity`: Surface relative humidity ($\\%$).
7. `Wind_Speed`: 10m wind velocity ($\\text{m/s}$).
8. `Rainfall`: Surface precipitation ($\\text{mm}$).
9. `PBL_Height`: Boundary layer mixing depth ($\\text{m}$).
10. `ventilation_index`: $PBLH \\times WS$ ($\\text{m}^2/\\text{s}$).
11. `dew_point_approx`: Estimated dew point ($^{\\circ}\\text{C}$).
12. `AOD`: Aerosol Optical Depth ($550\\text{ nm}$).
13. `aod_scan_count`: Number of valid satellite scans.
14. `aod_available`: Binary satellite retrieval flag.
15. `meteo_available`: Binary weather reanalysis flag.
16. `month`: Seasonal indicator ($1 - 12$).
17. `day_of_week`: Weekly cycle indicator.

### 2.2 Operational Dataset Generation
The trained spatial model inferred daily particulate concentrations across all 26,001 cells across the four major Indian meteorological seasons, generating `data/processed/spatial_aqi_predictions.parquet` (104,004 rows):
- **Winter (DJF):** Severe regional particulate trapping across the Indo-Gangetic Plain (mean AQI $> 320$, "Very Poor" to "Severe").
- **Pre-Monsoon (MAM):** High dust loading across Rajasthan and western corridors (elevated $\\text{PM}_{10}$).
- **Monsoon (JJAS):** Heavy wet deposition and atmospheric scavenging (mean AQI $< 65$, "Good" to "Satisfactory").
- **Post-Monsoon (ON):** Rapid post-harvest agricultural stubble burning and meteorological inversion onset (sharp spike in northern $\\text{PM}_{2.5}$).

---

## 3. Atmospheric What-If Simulator: Physics-Informed Interactive Policy Engine

Section 5 of the VayuDrishti dashboard provides an interactive **What-If Atmospheric Simulator** allowing policymakers, urban planners, and researchers to simulate the environmental impact of emission reductions and meteorological shifts.

### 3.1 Mathematical Formulation of the Simulation
The simulator applies parametric perturbation scaling to baseline feature vectors $\\mathbf{x}$ before passing them into the model inference pipeline:

$$\\mathbf{x}_{\\text{sim}} = \\mathcal{T}(\\mathbf{x}; \\Delta_{\\text{emission}}, \\Delta_{WS}, \\Delta_{PBLH}, \\Delta_{P})$$

Where the transformation vector $\\mathcal{T}$ modifies features according to atmospheric dispersion physics:

1. **Emission Reduction Multiplier ($\\alpha_{\\text{emis}} \\in [-50\\%, +50\\%]$):**
   Scales prior particulate inertia and precursor proxy terms:
   $$PM_{2.5,\\text{lag}} \\leftarrow PM_{2.5,\\text{lag}} \\times (1 + \\alpha_{\\text{emis}})$$
   $$AOD \\leftarrow AOD \\times (1 + 0.65 \\cdot \\alpha_{\\text{emis}})$$
2. **Wind Speed Perturbation ($\\Delta_{WS} \\in [-5.0, +5.0]\\ \\text{m/s}$):**
   Modifies horizontal dispersion. The Ventilation Index is recalculated dynamically:
   $$WS_{\\text{sim}} = \\max(0.2, WS + \\Delta_{WS})$$
   $$VI_{\\text{sim}} = PBLH \\times WS_{\\text{sim}}$$
3. **Boundary Layer Depth Adjustment ($\\Delta_{PBLH} \\in [-500, +1000]\\ \\text{m}$):**
   Simulates thermal inversion breakdown or compression:
   $$PBLH_{\\text{sim}} = \\max(100.0, PBLH + \\Delta_{PBLH})$$
   $$VI_{\\text{sim}} = PBLH_{\\text{sim}} \\times WS_{\\text{sim}}$$
4. **Rainfall Scavenging Adjustment ($\\Delta_P \\in [0, 50]\\ \\text{mm}$):**
   Simulates wet precipitation scavenging:
   $$P_{\\text{sim}} = P + \\Delta_P$$
   $$RH_{\\text{sim}} = \\min(100.0, RH + 0.5 \\cdot \\Delta_P)$$

### 3.2 Real-Time Feedback and Policy Insights
When an environmental engineer simulates a $30\\%$ emission reduction coupled with a $2.0\\text{ m/s}$ increase in wind speed during a severe Delhi pollution episode:
- The predicted $\\text{PM}_{2.5}$ drops from $280\\ \\mu\\text{g/m}^3$ to $165\\ \\mu\\text{g/m}^3$.
- The resulting AQI category transitions from **"Severe" (412)** down to **"Very Poor" (335)**.
- The dashboard immediately computes the delta ($\\Delta = -77\\ \\text{AQI points}$) and renders side-by-side gauge comparisons.
"""

write_doc("reports/01_Project_Overview_and_Introduction.md", doc_01)
write_doc("reports/02_AQI_Data_Collection_and_Preprocessing.md", doc_02)
write_doc("reports/03_AQI_Feature_Engineering_and_Model_Training.md", doc_03)
write_doc("reports/04_AQI_Evaluation_and_Results.md", doc_04)
write_doc("reports/05_Spatial_AQI_and_Environmental_Simulation.md", doc_05)
