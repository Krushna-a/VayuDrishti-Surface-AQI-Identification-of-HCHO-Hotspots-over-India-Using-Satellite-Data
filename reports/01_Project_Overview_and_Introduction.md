# VayuDrishti: Project Overview and Introduction

**Document Identifier:** `reports/01_Project_Overview_and_Introduction.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**System Name:** VayuDrishti (वायु दृष्टि) – India-Wide Hourly Air Quality Prediction and HCHO Hotspot Intelligence System  
**Target Audience:** Academic Evaluators, B.Tech Students, Environmental Data Scientists, and Geospatial Engineers  

---

## 1. Executive Summary

Air pollution is among the most severe public health emergencies in India, contributing to over 1.6 million premature deaths annually according to the Global Burden of Disease study. Across the Indo-Gangetic Plain (IGP), northern industrial belts, and rapidly expanding urban corridors, ambient concentrations of Fine Particulate Matter ($\text{PM}_{2.5}$) and Coarse Particulate Matter ($\text{PM}_{10}$) routinely exceed the National Ambient Air Quality Standards (NAAQS) and World Health Organization (WHO) safety guidelines by factors of 5 to 20 during the post-monsoon and winter months.

**VayuDrishti** (meaning *Vision of the Wind* or *Atmospheric Sight*) is an integrated environmental intelligence system engineered to address two fundamental deficiencies in India's current air quality monitoring infrastructure:
1. **The Spatial Monitoring Gap:** While India spans over 3.287 million square kilometers, official Continuous Ambient Air Quality Monitoring Stations (CAAQMS) operated by the Central Pollution Control Board (CPCB) are clustered heavily in major tier-1 metropolitan cities (e.g., Delhi NCR, Mumbai, Kolkata, Bengaluru). Vast semi-urban and rural areas lack continuous ground monitors.
2. **The Unmonitored Precursor Gas Blind Spot:** Ground stations monitor criteria pollutants ($\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, $\text{O}_3$, $\text{NH}_3$) but largely ignore Volatile Organic Compounds (VOCs) such as Formaldehyde ($\text{HCHO}$), which acts as a major atmospheric precursor to ground-level ozone and secondary organic aerosols (SOA).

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
- A stable boundary layer forms due to thermal inversions, trapping surface emissions within a shallow planetary boundary layer ($< 300\text{ m}$).
- Wind speeds plummet to low levels ($< 1.5\text{ m/s}$), severely reducing horizontal advection.
- High emissions from agricultural residue burning (paddy stubble burning in Punjab and Haryana), domestic biomass combustion for heating, industrial boilers, brick kilns, and vehicular exhausts saturate the atmosphere.

### 2.2 Core Operational Challenges
1. **Lack of Early Warning:** Decision-makers, hospitals, and citizens typically receive *lagging* observations rather than forward-looking hourly predictions.
2. **Spatial Blind Spots:** Of India's 700+ districts, hundreds possess zero real-time continuous air quality monitors. Interpolating station readings over hundreds of kilometers using simple inverse-distance weighting (IDW) yields physically invalid results in complex topography.
3. **Absence of Precursor Diagnostics:** While $\text{PM}_{2.5}$ captures the symptoms of air pollution, it does not reveal the spatial presence of volatile organic precursors like Formaldehyde ($\text{HCHO}$), which drive atmospheric photochemistry.

---

## 3. Project Objectives and Scope

### 3.1 Primary Technical Objectives
1. **Engine 1: Multi-Horizon Station AQI Forecasting:**
   - Train and validate machine learning regressors on 204,843 hourly records across 13 diverse CPCB CAAQMS stations spanning 8 states/UTs (2024–2026).
   - Forecast next-hour ($t+1\text{h}$) and 6-hour-ahead ($t+6\text{h}$) concentrations of $\text{PM}_{2.5}$ and $\text{PM}_{10}$.
   - Compute official Indian National AQI scores using the piecewise linear sub-index formula mandated by the CPCB.
2. **Engine 1B: High-Resolution Spatial AQI Surface Mapping:**
   - Train spatial regressors mapping 17 surface, satellite, and meteorological features to daily $\text{PM}_{2.5}$ and $\text{PM}_{10}$ concentrations.
   - Infer continuous air quality across an all-India regular grid of 26,001 cells at $0.1^\circ \times 0.1^\circ$ resolution (~$11.1\text{ km} \times 11.1\text{ km}$).
3. **Engine 1C: Atmospheric What-If Simulator & Uncertainty Quantification:**
   - Implement an interactive physics-informed simulator enabling environmental engineers to model policy interventions (e.g., $30\%$ emission cuts, boundary layer expansion, wind flushing).
   - Characterize model predictive uncertainty across space and time using Monte Carlo Dropout and ensemble variance estimation.
4. **Engine 2: Satellite-Derived HCHO Hotspot Intelligence:**
   - Ingest high-resolution Copernicus Sentinel-5P TROPOMI Level-3 tropospheric $\text{HCHO}$ column densities across 26,001 grid cells across four distinct meteorological seasons (104,004 observations).
   - Identify statistically extreme anomalies ($Z \ge 2.0$) and cluster them into coherent spatial emission hotspots using density-based spatial clustering (DBSCAN) with Haversine spherical metrics.
   - Investigate potential source drivers using cross-lagged Pearson correlation against NASA FIRMS Fire Radiative Power (FRP) and 48-hour kinematic backward air parcel advection trajectories.
5. **Interactive Unified Dashboard:**
   - Build a production-grade, 8-section Streamlit web interface with PyDeck 3D geospatial maps, Plotly interactive analytics, and station health diagnostics.

### 3.2 Scope Boundaries and Methodological Guardrails
To preserve scientific integrity, the project adheres to strict operational boundaries:
- **Decoupled Analytical Engines:** The AQI Prediction Engine operates exclusively on ground criteria pollutants ($\text{PM}_{2.5}$, $\text{PM}_{10}$) and local atmospheric drivers. The HCHO Hotspot Engine operates on satellite tropospheric column densities ($\mu\text{mol/m}^2$). The two engines are presented together in the UI for holistic intelligence but are never mathematically blended into an invalid hybrid index.
- **Two-Pollutant Particulate Proxy:** Official Indian AQI mandates monitoring at least 3 pollutants (with one being $\text{PM}_{2.5}$ or $\text{PM}_{10}$). In our benchmark operational store, continuous hourly data for gaseous pollutants ($\text{SO}_2, \text{NO}_2, \text{CO}, \text{O}_3$) exhibits severe sensor dropout. The engine rigorously implements a 2-pollutant particulate proxy ($AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$) which represents the true governing sub-index in $>92\%$ of Indian pollution episodes.
- **Offline Historical Archive Replay:** To ensure test reproducibility and eliminate live network downtime during academic defense, the operational dashboard runs on a curated historical replay archive (January 2024 to early 2026).

---

## 4. Key Scientific and Engineering Innovations

| Dimension | Conventional Air Quality Tools | VayuDrishti Solution |
| :--- | :--- | :--- |
| **Prediction Granularity** | 24-hour daily averages or static nearest-station lookup | Real-time hourly forecasting ($t+1\text{h}$ and $t+6\text{h}$) with dynamic lag structures |
| **Spatial Coverage** | Point-source measurements restricted to ~500 stations nationwide | Full 26,001-cell continuous all-India grid ($0.1^\circ$ resolution) mapping unmonitored zones |
| **Model Architecture** | Simple persistence or black-box neural networks | Champion HistGradientBoosting regressor ($R^2=0.9079$, MAE 13.39) benchmarked against Random Forest, XGBoost, and CNN-LSTM |
| **Precursor Gas Tracking** | Neglected entirely due to lack of ground VOC sensors | Satellite-derived Sentinel-5P TROPOMI HCHO anomaly detection and DBSCAN hotspot clustering |
| **Source Attribution** | Qualitative assumptions | Empirical FRP lag correlation (peak $r=0.9792$ at $\tau=1$ day in Punjab) and 48-hour backward trajectories |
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
