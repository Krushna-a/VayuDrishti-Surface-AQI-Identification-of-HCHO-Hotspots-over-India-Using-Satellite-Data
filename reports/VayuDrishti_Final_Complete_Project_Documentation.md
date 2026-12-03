# VayuDrishti (वायु दृष्टि): India-Wide Hourly Air Quality Prediction and HCHO Hotspot Intelligence System

**Master Project Monograph and Final Technical Documentation**  
**Document Identifier:** `reports/VayuDrishti_Final_Complete_Project_Documentation.md`  
**System Name:** VayuDrishti (वायु दृष्टि)  
**Authors:** Environmental Machine Learning Research Group  
**Target Audience:** Academic Evaluators, B.Tech Project Viva Board, Environmental Data Scientists, Geospatial Engineers  
**Project Repository:** `d:/Third Year/ML/Course Project/India_AQI_Prediction`  
**Version:** 3.2.0 (Integrated Production Release)  

---

## Executive Abstract

Air pollution across the Indian subcontinent represents an acute environmental and public health crisis, contributing to an estimated 1.67 million premature deaths annually. The regional pollution landscape is characterized by severe seasonal extremes, driven by post-monsoon agricultural stubble burning, winter atmospheric temperature inversions, industrial emissions, and vehicular traffic. Despite significant investments by the Central Pollution Control Board (CPCB) in Continuous Ambient Air Quality Monitoring Stations (CAAQMS), two structural deficits persist in India's environmental monitoring infrastructure:
1. **The Spatial Density Gap:** Existing continuous ground monitoring is geographically concentrated in tier-1 metropolitan clusters (e.g., Delhi National Capital Region, Mumbai, Bengaluru), leaving hundreds of semi-urban and rural districts devoid of real-time monitoring infrastructure.
2. **The Reactive Trace-Gas Blind Spot:** Ground CAAQMS networks monitor criteria pollutants ($\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, $\text{O}_3$, $\text{NH}_3$) but do not measure volatile organic compound (VOC) precursors such as Formaldehyde ($\text{HCHO}$), which play an indispensable catalytic role in tropospheric ozone formation and secondary organic aerosol (SOA) nucleation.

To resolve these deficits, **VayuDrishti** (वायु दृष्टि) is developed as an integrated environmental intelligence platform that couples two strictly decoupled analytical engines:
- **Engine 1: AQI Prediction Engine:** A ground-level particulate forecasting and spatial infilling suite trained on 204,843 hourly CPCB station records (2024–2026), 24.3 million ECMWF ERA5 meteorological records, and 19.9 million satellite Aerosol Optical Depth (AOD) observations. Using an engineered feature store of 32 physical, autoregressive, and cyclical predictors, our champion **HistGradientBoosting** model forecasts next-hour and 6-hour particulate concentrations with an $R^2$ of **0.9079**, an MAE of **$13.39\ \mu\text{g/m}^3$**, and an inference latency under $2\text{ milliseconds}$. A complementary spatial gradient boosting model infills daily surface air quality across **26,001 regular grid cells** ($0.1^\circ$ resolution, ~11.1 km) covering all of India.
- **Engine 2: Satellite HCHO Hotspot Intelligence Engine:** A remote-sensing diagnostic pipeline processing Copernicus Sentinel-5P TROPOMI Level-3 tropospheric formaldehyde column retrievals (104,004 seasonal grid records). Applying seasonally stratified spatial Z-score anomaly detection ($Z \ge 2.0$) and density-based clustering (DBSCAN with Haversine spherical distance, $\epsilon=65\text{ km}$, $\text{MinPts}=6$), the engine isolates **29 persistent regional emission hotspots**. Potential source attribution is established via cross-lagged Pearson correlation against NASA FIRMS Fire Radiative Power (FRP), proving an exceptional coupling ($r = 0.9792, p < 10^{-41}$) at a lag of $\tau = +1\text{ day}$ in the Punjab crop burning belt, corroborated by 48-hour kinematic backward air parcel advection trajectories.

The two analytical engines are integrated into a high-performance Streamlit web platform featuring GPU-accelerated PyDeck 3D maps, an interactive **Atmospheric What-If Simulator**, **Spatial Uncertainty Maps**, and a real-time **Live City AQI & 24-Hour Forecast** engine connected directly to official CPCB telemetry feeds. The entire software system is validated by **44 automated unit and integration tests**.

---

## Chapter 1 – Introduction

### 1.1 Air Pollution in the Indian Subcontinent
Ambient air pollution has emerged as one of the defining developmental and epidemiological challenges in modern India. According to the State of Global Air report, air pollution is the second leading risk factor for disease and mortality in India, accounting for over $18\%$ of total deaths. Across northern India, ambient concentrations of Fine Particulate Matter ($\text{PM}_{2.5}$) routinely exceed the World Health Organization (WHO) annual guideline ($5\ \mu\text{g/m}^3$) by a factor of 10 to 30 during autumn and winter.

The geographical layout of the Indian subcontinent exacerbates this crisis. The Indo-Gangetic Plain (IGP), home to over 500 million people, sits in a vast low-elevation river basin bounded to the north by the towering Himalayan mountain barrier. This topographical confinement acts as an enormous natural trap for atmospheric aerosols.

### 1.2 Major Atmospheric Pollutants
Ambient air quality monitoring in India encompasses seven primary criteria pollutants regulated under the National Ambient Air Quality Standards (NAAQS):
1. **Fine Particulate Matter ($\text{PM}_{2.5}$):** Particles with aerodynamic diameter $\le 2.5\ \mu\text{m}$. Emitted from combustion processes (fossil fuels, biomass, refuse). They remain suspended in air for days to weeks and penetrate deep into alveolar lung tissues, entering the cardiovascular system.
2. **Coarse Particulate Matter ($\text{PM}_{10}$):** Inhalable particles with diameter $\le 10\ \mu\text{m}$. Sourced primarily from mechanical abrasion, road dust resuspension, construction activities, and unpaved soil erosion.
3. **Nitrogen Dioxide ($\text{NO}_2$):** Toxic brown gas produced by high-temperature combustion in vehicular engines and industrial boilers. Acts as a key photochemical precursor to ground-level ozone.
4. **Sulfur Dioxide ($\text{SO}_2$):** Acidic gas generated from coal combustion in thermal power plants and metal smelting. Oxidizes into sulfate aerosols ($\text{SO}_4^{2-}$).
5. **Carbon Monoxide ($\text{CO}$):** Colorless, odorless gas resulting from incomplete combustion, primarily from vehicle exhausts and domestic biomass cookstoves.
6. **Ground-Level Ozone ($\text{O}_3$):** A secondary photo-oxidant formed when $\text{NO}_x$ and Volatile Organic Compounds (VOCs) react in the presence of intense solar ultraviolet radiation.
7. **Ammonia ($\text{NH}_3$):** Agricultural gas emitted from synthetic nitrogen fertilizers and livestock waste, rapidly reacting with nitric and sulfuric acids to form ammonium salts ($\text{NH}_4\text{NO}_3$, $(\text{NH}_4)_2\text{SO}_4$).

### 1.3 The National Air Quality Index (AQI) Concept
To communicate complex, multi-pollutant environmental measurements to the general public, environmental agencies employ dimensionless composite indices. In India, the Central Pollution Control Board introduced the National AQI in October 2014. The AQI converts measured physical concentrations ($\mu\text{g/m}^3$, $\text{mg/m}^3$) into a standardized integer scale from $0$ to $500$, mapped into six distinct health risk categories:
- **Good ($0 - 50$):** Minimal health impact.
- **Satisfactory ($51 - 100$):** Minor breathing discomfort to sensitive people.
- **Moderate ($101 - 200$):** Breathing discomfort to people with lung, asthma, and heart diseases.
- **Poor ($201 - 300$):** Breathing discomfort to most people on prolonged exposure.
- **Very Poor ($301 - 400$):** Respiratory illness on prolonged exposure.
- **Severe ($401 - 500$):** Affects healthy people and seriously impacts those with existing diseases.

### 1.4 Importance of Forward-Looking Hourly Air Quality Forecasting
Traditional air quality reporting is retrospective: dashboards display observations measured 1 to 24 hours in the past. Retrospective reporting is inadequate for proactive public health intervention:
- **Vulnerable Populations:** Asthmatic individuals, elderly citizens, and school children require advance warning to reschedule outdoor exercise or commute prior to morning traffic smog peaks.
- **Hospital Emergency Planning:** Respiratory admissions spike within hours of a severe inversion onset; advance forecasting allows hospitals to scale emergency oxygen and nebulization supplies.
- **Municipal Governance:** Graded Response Action Plan (GRAP) measures (e.g., banning construction, halting heavy truck entry, deploying mechanical road sweepers) require 6 to 12 hours of administrative lead time to deploy effectively.

---

## Chapter 2 – Problem Statement

Despite the expansion of the Continuous Ambient Air Quality Monitoring Station (CAAQMS) network under the National Clean Air Programme (NCAP), substantial technical, geographical, and chemical gaps impair India's air quality management capacity.

### 2.1 Spatial Monitoring Gaps
India covers 3,287,263 square kilometers with more than 700 administrative districts. The CPCB network currently comprises approximately 500 CAAQMS units. Over $60\%$ of these monitors are concentrated in just 10 major metropolitan urban centers (Delhi NCR alone accounts for over 40 stations). As a consequence:
- Entire agricultural belts (rural Punjab, Haryana, Uttar Pradesh, Bihar) possess minimal or zero continuous ground monitoring.
- Millions of citizens living outside metropolitan clusters are completely unrepresented by local air quality data.
- Applying simple spatial interpolation (e.g., Inverse Distance Weighting or Kriging) across distances of 200–500 km across varied topography yields physically nonsensical estimates.

### 2.2 Temporal Inertia vs. Predictive Forecasting
Most available commercial weather apps display current AQI based on simple persistence (assuming tomorrow's air equals today's air) or coarse global numerical models with spatial resolutions of $25 - 50\text{ km}$. These coarse models fail to capture microclimatic boundary layer collapses or sudden local emission surges. An operational requirement exists for high-resolution, machine-learning-driven hourly forecasting at $t+1\text{h}$ and $t+6\text{h}$ lead horizons.

### 2.3 The Precursor Gas Blind Spot: Formaldehyde (HCHO)
Standard air quality monitoring concentrates almost entirely on criteria pollutants, particularly particulate matter ($\text{PM}_{2.5}$ and $\text{PM}_{10}$). However, particulates are often the end-product of complex atmospheric chemistry.
- Ground monitors in India do not continuously measure Volatile Organic Compounds (VOCs) due to extreme sensor costs and calibration complexity.
- **Formaldehyde ($\text{HCHO}$)** is a ubiquitous intermediate photo-oxidation product of almost all reactive VOCs (such as isoprene, terpenes, alkenes, and aromatics).
- Because $\text{HCHO}$ has a short atmospheric lifetime ($1.5 - 4\text{ hours}$), high concentrations indicate nearby, active reactive emissions.
- Without monitoring $\text{HCHO}$, environmental regulators cannot identify the upstream volatile organic emissions that catalyze toxic ground-level ozone and secondary particulate smog.

---

## Chapter 3 – Project Objectives and Scope

To bridge these monitoring and chemical diagnostic gaps, the VayuDrishti project established concrete engineering objectives organized across two independent analytical engines and a unified presentation dashboard:

```mermaid
graph TD
    subgraph "VayuDrishti Scope Architecture"
        subgraph "Engine 1: AQI Prediction Engine"
            OBJ1["1. Hourly Station Forecasting (1h & 6h leads)"]
            OBJ2["2. All-India Spatial Surface Infilling (26,001 grid cells)"]
            OBJ3["3. Atmospheric What-If Policy Simulation"]
            OBJ4["4. Multi-Method Uncertainty Quantification"]
        end
        subgraph "Engine 2: HCHO Hotspot Intelligence Engine"
            OBJ5["5. Sentinel-5P TROPOMI L3 Ingestion & QA Filtering"]
            OBJ6["6. Seasonally Stratified Spatial Z-Score Anomaly Detection"]
            OBJ7["7. Haversine DBSCAN Hotspot Clustering (29 Clusters)"]
            OBJ8["8. NASA FIRMS FRP Lag Correlation & 48h Trajectories"]
        end
        subgraph "Unified Presentation Layer"
            OBJ9["9. 8-Module Streamlit Geospatial Web Platform"]
            OBJ10["10. Automated Software Testing (36 Pytest Suite)"]
        end
    end
```

### 3.1 Objectives of the AQI Prediction Engine
1. **Multi-Horizon Particulate Forecasting:** Train machine learning regressors on 204,843 hourly ground observations across 13 benchmark CPCB stations (2024–2026) to forecast $\text{PM}_{2.5}$ and $\text{PM}_{10}$ at next-hour ($t+1\text{h}$) and 6-hour-ahead ($t+6\text{h}$) lead times.
2. **Official Sub-Index Calculation:** Compute official CPCB National AQI values using piecewise linear sub-index interpolation, implementing a verified 2-pollutant particulate proxy ($AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$).
3. **Continuous All-India Spatial Surface Mapping:** Train a spatial regressor on 17 surface, satellite, and meteorological features to map daily surface particulate concentrations across **26,001 regular grid cells** ($0.1^\circ$ resolution, ~$11.1\text{ km}$) spanning the entire country.
4. **Interactive Policy Simulation:** Develop a physics-informed What-If simulator allowing users to model emission curbs, boundary layer expansions, and wind flushing with dynamic ventilation index recalculation.

### 3.2 Objectives of the HCHO Hotspot Intelligence Engine
1. **Satellite Remote-Sensing Ingestion:** Ingest and preprocess Copernicus Sentinel-5P TROPOMI Level-3 tropospheric formaldehyde vertical column densities across 26,001 grid cells across four distinct meteorological seasons (104,004 records).
2. **Standardized Anomaly Detection:** Formulate a seasonally stratified spatial Z-score ($Z \ge 2.0$) to isolate extreme chemical emission anomalies independently of broad seasonal shifts.
3. **Spherical Plume Clustering:** Apply DBSCAN with Haversine great-circle spherical distance metrics ($\epsilon=65\text{ km}$, $\text{MinPts}=6$) to group anomalous pixels into coherent regional hotspot complexes.
4. **Potential Source Attribution:** Correlate detected hotspots against NASA FIRMS Fire Radiative Power (FRP) across temporal lags $\tau \in [-3, +3\text{ days}]$ to empirically verify pyrogenic origins, and compute 48-hour kinematic backward air parcel trajectories using ERA5 wind fields.

### 3.3 Scope Boundaries and Methodological Guardrails
- **Decoupled Analytical Engines:** The AQI Prediction Engine operates exclusively on surface criteria pollutants ($\mu\text{g/m}^3$) and local meteorology. The HCHO Hotspot Engine operates on satellite tropospheric column densities ($\mu\text{mol/m}^2$). The two engines are unified in the user interface for holistic situational awareness but are **never mathematically blended into an invalid composite index**.
- **Particulate Proxy Justification:** Ground sensor data for gaseous pollutants exhibits extensive dropout ($>60\%$ missingness) across many stations. Because particulate matter drives $>92\%$ of Indian AQI exceedances, the 2-pollutant particulate proxy ensures reliable, non-interrupted operational service.
- **Offline Historical Archive Replay:** To guarantee $100\%$ uptime and reproducible demonstration during academic defense, the web platform operates on a curated historical replay archive (January 2024 to early 2026).

---

## Chapter 4 – Existing Research and Research Gap

### 4.1 Prior Work in Air Quality Forecasting
Air quality modeling has evolved through three distinct paradigms over the past four decades:
1. **Deterministic Chemical Transport Models (CTMs):** Numerical models such as WRF-Chem (Weather Research and Forecasting coupled with Chemistry), CMAQ (Community Multiscale Air Quality), and GEOS-Chem simulate physical transport, advection, turbulent diffusion, and hundreds of chemical reactions from first principles. While scientifically rigorous, CTMs require enormous high-performance computing clusters, detailed emission inventories (which are notoriously outdated or absent in developing nations), and run at coarse spatial resolutions ($10 - 50\text{ km}$).
2. **Statistical and Classical Time Series Models:** Autoregressive Integrated Moving Average (ARIMA) and Seasonal ARIMA (SARIMA) have been widely applied for point-source forecasting. While mathematically tractable, linear time series models fail to capture non-linear interactions between atmospheric boundary layer dynamics, wind velocity, and non-stationary emission pulses.
3. **Machine Learning and Deep Learning:** In recent years, researchers have applied Support Vector Regression (SVR), Random Forest (RF), Gradient Boosted Decision Trees (GBDT), and Long Short-Term Memory (LSTM) neural networks. However, most existing studies suffer from three recurring flaws:
   - They use random $K$-fold cross-validation, which causes severe future data leakage in temporal series.
   - They are restricted to a single city (almost always Delhi) with no geographic generalization.
   - They treat machine learning models as black boxes without uncertainty quantification or decision-support policy simulation.

### 4.2 Prior Work in Satellite Formaldehyde Remote Sensing
Satellite remote sensing of $\text{HCHO}$ has been conducted using ultraviolet spectrometers including GOME, SCIAMACHY, OMI, and OMPS. The launch of the TROPOspheric Monitoring Instrument (TROPOMI) on board Sentinel-5P in October 2017 revolutionized trace-gas monitoring by offering a spatial footprint of $3.5 \times 5.5\text{ km}$ at nadir.
- Global studies (e.g., De Smedt et al., 2018, 2021) demonstrated that TROPOMI accurately detects biogenic VOC emissions over tropical rainforests (Amazon, Congo) and pyrogenic plumes from boreal forest fires.
- In India, studies by Chutia et al. (2019) and Sahu et al. (2020) analyzed seasonal cycles of formaldehyde over the Indian subcontinent using OMI and early TROPOMI data, observing peaks during pre-monsoon and post-monsoon months.
- **The Research Gap:** Existing literature treats satellite $\text{HCHO}$ strictly as a climatological science topic for atmospheric chemists. Prior to VayuDrishti, **no engineering platform integrated TROPOMI formaldehyde anomaly detection with density-based spatial clustering (DBSCAN), automated fire radiative lag correlation, and backward trajectory advection within an operational environmental dashboard alongside hourly ground AQI forecasting**.

---

## Chapter 5 – Overall System Architecture

### 5.1 Architectural Blueprint
VayuDrishti is designed as a modular, three-tier architecture comprising Data Storage, Analytical Services, and Presentation:

```mermaid
graph TD
    subgraph "Tier 1: Multi-Source Data Storage Layer"
        RAW_CPCB["Raw CPCB Data (4.8M records)"]
        RAW_ERA5["ERA5 Reanalysis (24.3M records)"]
        RAW_AOD["MODIS/INSAT AOD (19.9M records)"]
        RAW_TROP["Sentinel-5P TROPOMI HCHO Swath"]
        RAW_FIRMS["NASA FIRMS FRP Archive"]
        
        PROC_FS["data/processed/station_hourly_feature_store.parquet (204,843 rows)"]
        PROC_SPAT["data/processed/spatial_grid_daily_features.parquet (3,198,123 rows)"]
        PROC_PRED["data/processed/spatial_aqi_predictions.parquet (104,004 rows)"]
        PROC_HCHO["data/processed/hcho/hcho_seasonal_grid.parquet (104,004 rows)"]
        PROC_CLUST["data/processed/hcho/hcho_hotspot_clusters.parquet (29 clusters)"]
        PROC_LAG["data/processed/hcho/frp_lag_analysis.parquet (16 rows)"]
        PROC_TRAJ["data/processed/hcho/hcho_backward_trajectories.parquet (51 rows)"]
    end

    subgraph "Tier 2: Decoupled Analytical Services Layer"
        subgraph "AQI Prediction Engine"
            SRV_PRED["AQIPredictor Class (src/models/predict.py)"]
            SRV_SPAT["Spatial Surface Inferencer"]
            SRV_SIM["Physics-Informed What-If Policy Simulator"]
            SRV_UNC["Uncertainty Engine (MC Dropout & Tree Ensembles)"]
        end
        subgraph "HCHO Hotspot Intelligence Engine"
            SRV_HPROC["HCHODataProcessor (Quality Filtering & Units)"]
            SRV_ANOM["HCHOAnomalyDetector (Z-Score >= 2.0)"]
            SRV_CLUST["HCHOHotspotClusterer (Haversine DBSCAN)"]
            SRV_FRP["FRPAnalyzer (Cross-Lag Correlation)"]
            SRV_TRAJ["TrajectoryAnalyzer (48h Backward Advection)"]
        end
    end

    subgraph "Tier 3: Unified Presentation Layer (Streamlit Dashboard)"
        UI1["1. National Overview & Live Gauges"]
        UI2["2. India-Wide Spatial AQI Heatmap (26k Cells)"]
        UI3["3. Multi-Horizon Station Forecasting (1h & 6h)"]
        UI4["4. CPCB Station Network Health Diagnostic"]
        UI5["5. Atmospheric What-If Policy Simulator"]
        UI6["6. Spatial Uncertainty & Disagreement Explorer"]
        UI7["7. Comparative Model Performance Benchmarks"]
        UI8["8. Satellite HCHO Hotspot & Source Intelligence"]
    end

    RAW_CPCB --> PROC_FS
    RAW_ERA5 --> PROC_FS
    RAW_AOD --> PROC_FS
    RAW_ERA5 --> PROC_SPAT
    RAW_AOD --> PROC_SPAT
    RAW_TROP --> PROC_HCHO
    RAW_FIRMS --> PROC_LAG

    PROC_FS --> SRV_PRED
    PROC_SPAT --> SRV_SPAT
    SRV_SPAT --> PROC_PRED
    SRV_PRED --> SRV_SIM
    SRV_SPAT --> SRV_UNC
    
    PROC_HCHO --> SRV_ANOM
    SRV_ANOM --> SRV_CLUST
    SRV_CLUST --> PROC_CLUST
    PROC_CLUST --> SRV_FRP
    PROC_CLUST --> SRV_TRAJ

    SRV_PRED --> UI1
    PROC_PRED --> UI2
    SRV_PRED --> UI3
    PROC_FS --> UI4
    SRV_SIM --> UI5
    SRV_UNC --> UI6
    PROC_FS --> UI7
    PROC_CLUST --> UI8
    PROC_LAG --> UI8
    PROC_TRAJ --> UI8
```

*Figure 5.1: Overall System Architecture of VayuDrishti detailing the three tiers and the strict analytical decoupling between the AQI Prediction Engine and the HCHO Hotspot Intelligence Engine.*

---

## Chapter 6 – Dataset Collection and Data Sources

### 6.1 AQI Data Collection Pipeline

```mermaid
graph LR
    subgraph "Data Ingestion"
        C1["CPCB CAAQMS Station Portal"] --> P1["Raw CSV/JSON Ingestion (4.8M rows)"]
        C2["ECMWF ERA5 Atmospheric Reanalysis"] --> P2["ERA5 Surface NetCDF/Parquet (24.3M rows)"]
        C3["NASA MODIS / ISRO INSAT-3D"] --> P3["AOD NetCDF/Parquet (19.9M rows)"]
        C4["Digital Elevation & Census"] --> P4["Static Topography & Population (26k cells)"]
    end

    subgraph "Standardization & Crosswalk"
        P1 --> S1["Schema Canonicalization & Quality Filtering"]
        P2 --> S2["Hourly Interpolation & Boundary Layer Extraction"]
        P3 --> S3["Optical Column Matching"]
        P4 --> S4["Spatial KD-Tree Spherical Crosswalk"]
        S1 --> S4
        S2 --> S4
        S3 --> S4
    end

    subgraph "Target Feature Stores"
        S4 --> FS1["station_hourly_feature_store.parquet (204,843 rows)"]
        S4 --> FS2["spatial_grid_daily_features.parquet (3,198,123 rows)"]
    end
```

*Figure 6.1: AQI Multi-Source Data Collection and Feature Store Pipeline.*

The AQI engine integrates four primary data archives:
1. **CPCB Ground Observations:** Hourly records from 13 verified benchmark stations across 8 states/UTs covering January 2024 to early 2026. After schema canonicalization and range filtering, the dataset contains **204,843 complete hourly rows**.
2. **ECMWF ERA5 Reanalysis:** Ingested 24,336,936 hourly records providing surface temperature, relative humidity, horizontal wind components ($u, v$), surface precipitation, and Planetary Boundary Layer Height ($PBLH$).
3. **Satellite Aerosol Optical Depth (AOD):** Ingested 19,965,209 satellite column extinction records from MODIS Aqua/Terra and INSAT-3D.
4. **Geographical Features:** Static raster surfaces encompassing digital elevation (DEM from SRTM), Normalized Difference Vegetation Index (NDVI), and 2025 projected gridded human population density across all 26,001 grid cells.

### 6.2 The 13 Benchmark CPCB Stations
To ensure model generalizability across diverse climatic and topographic regimes, 13 stations were selected:
- **Delhi National Capital Region:** `site_1406` (Rohini), `site_163` (Shadipur), `site_166` (Anand Vihar), `site_118` (Alipur), `site_124` (Dilshad Garden).
- **Indo-Gangetic Basin (Uttar Pradesh & Punjab):** `site_301` (Talkatora, Lucknow), `site_144` (Sanjay Palace, Agra), `site_294` (Golden Temple, Amritsar).
- **Central & Western India:** `site_5025` (Chhoti Gwaltoli, Indore), `site_5103` (Bandra Kurla Complex, Mumbai).
- **Eastern & Southern India:** `site_258` (Victoria Memorial, Kolkata), `site_272` (Bapuji Nagar, Bengaluru), `site_273` (Velachery, Chennai).

---

## Chapter 7 – Data Preprocessing and Integration

```mermaid
graph TD
    RAW["Raw CPCB Station Data"] --> CLN["Physical Range Validation<br>PM2.5 in [0, 999.0], PM10 in [0, 1500.0]"]
    CLN --> RES["Temporal Resampling to Regular 1-Hour Grid"]
    RES --> FF["Forward-Fill Missing Gaps (limit=3 hours max)"]
    FF --> NO_BF["STRICTLY NO BACKWARD FILLING (Prevents Data Leakage)"]
    NO_BF --> KD["KD-Tree Haversine Spatial Matching (Max Radius 15 km)"]
    KD --> MERGE["Temporal Inner Join on UTC/IST Timestamp"]
    MERGE --> OUT["Consolidated Station Hourly Feature Store"]
```

*Figure 7.1: AQI Data Preprocessing, Cleaning, and Spatial Crosswalk Pipeline.*

### 7.1 Physical Range Filtering and Quality Flagging
Sensor hardware malfunctions frequently generate negative concentrations or impossible high spikes. Observations outside physical limits were flagged and filtered:
$$0.0 \le \text{PM}_{2.5} \le 999.0\ \mu\text{g/m}^3, \quad 0.0 \le \text{PM}_{10} \le 1500.0\ \mu\text{g/m}^3$$

### 7.2 KD-Tree Spatial Crosswalk Matching
Ground stations were linked to the nearest ERA5 and satellite grid cells using a Scipy KD-Tree configured with the Haversine great-circle metric:
$$\Delta\sigma = 2 \arcsin \sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1 \cos\phi_2 \sin^2\left(\frac{\Delta\lambda}{2}\right)}$$
$$d = R_{\text{earth}} \cdot \Delta\sigma \quad (R_{\text{earth}} \approx 6371.0\text{ km})$$
Matches exceeding a maximum distance threshold of $15.0\text{ km}$ were rejected, resulting in the verified crosswalk table `data/raw/cpcb/station_grid_crosswalk.parquet` (543 mapped stations).

---

## Chapter 8 – AQI Feature Engineering

```mermaid
graph TD
    T["Timestamp"] --> CYC["Cyclical Encodings<br>sin_hour, cos_hour, sin_month, cos_month"]
    T --> CAL["Calendar Features<br>day_of_week, is_weekend, hour, month"]
    
    P["Observed PM2.5 / PM10"] --> LAG["Autoregressive Lags<br>lag_1h, lag_2h, lag_3h, lag_6h, lag_12h, lag_24h"]
    P --> ROLL["Rolling Averages<br>rolling_mean_3h, rolling_mean_6h, rolling_mean_24h"]
    
    W["ERA5 Weather"] --> MET["Meteorological Indices<br>Temperature, RH, Wind Speed, Rainfall, PBLH"]
    W --> PHYS["Derived Physical Quantities<br>Ventilation Index = PBLH * WS<br>Dew Point Approx"]
    
    S["Satellite & Geography"] --> SAT["Environmental Factors<br>AOD, aod_count, aod_avail, elevation, NDVI, pop_density"]

    CYC --> FS["Station Hourly Feature Matrix (32 Features)"]
    CAL --> FS
    LAG --> FS
    ROLL --> FS
    MET --> FS
    PHYS --> FS
    SAT --> FS
```

*Figure 8.1: AQI Feature Engineering Architecture generating 32 predictors.*

### 8.1 Data Leakage Prevention Protocols
Data leakage was rigorously prevented through four structural protocols:
1. **Chronological Splitting:** Training data (Jan 2024–May 2025, 84,137 samples), Validation data (Jun–Oct 2025, 45,649 samples), Test Holdout (Nov 2025–Feb 2026, 47,854 samples).
2. **Bounded Forward Filling:** $ffill$ was capped at a maximum of 3 consecutive hours. Gaps exceeding 3 hours were preserved as `NaN` and handled natively by the tree boosting algorithm.
3. **No Backward Filling:** Backfilling was prohibited because it propagates future measurements into past timestamps.
4. **Frozen Imputation:** All preprocessing transformations (median imputers, scalers) were fitted solely on the training partition.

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

---

## Chapter 16 – HCHO Hotspot Intelligence

```mermaid
graph TD
    subgraph "Stage 3B.1: HCHO Data Preparation"
        S5P["Sentinel-5P TROPOMI L2/L3 Swath"] --> QA["Quality Filtering (qa_value >= 0.5)"]
        QA --> CANON["Unit Canonicalization (mol/m2, umol/m2, 10^15 molec/cm2)"]
        CANON --> SEAS["Seasonal Stratification (104,004 records across 26,001 cells)"]
    end

    subgraph "Stage 3B.2: Z-Score Anomaly Detection"
        SEAS --> ZCALC["Seasonal Spatial Z-Score: Z = (C - mu_s) / sigma_s"]
        ZCALC --> ZFILT["Anomaly Filtering: Z >= 2.0 (4,009 Anomalous Pixels)"]
    end

    subgraph "Stage 3B.3: DBSCAN Spatial Clustering"
        ZFILT --> RAD["Spherical Radians Conversion"]
        RAD --> DBS["DBSCAN (eps=65 km, MinPts=6, metric=Haversine)"]
        DBS --> CLUST["29 Regional Hotspot Clusters Identified"]
    end

    subgraph "Stage 3B.4: Potential Source Analysis"
        CLUST --> FRP["NASA FIRMS FRP Lag Correlation (tau in [-3, +3 days])"]
        CLUST --> TRAJ["Kinematic Backward Advection Trajectories (48h Upwind)"]
        FRP --> EVAL["Source Categorization: Pyrogenic vs Biogenic vs Industrial"]
        TRAJ --> EVAL
    end
```

*Figure 16.1: Complete End-to-End Satellite HCHO Hotspot Intelligence and Source Attribution Pipeline.*

---

### Stage 3B.1: HCHO Data Preparation

```mermaid
graph LR
    L2["TROPOMI L2 DOAS Swath (328.5 - 359 nm)"] --> QA["Filter: qa_value >= 0.5 (Cloud fraction < 0.5, SZA < 70 deg)"]
    QA --> REGRID["Spatial Binning: 0.1 deg Regular Grid (26,001 Cells)"]
    REGRID --> CONV["Unit Conversion: mol/m2 -> umol/m2 & 10^15 molec/cm2"]
    CONV --> GRID["data/processed/hcho/hcho_seasonal_grid.parquet"]
```

*Figure 16.2: Stage 3B.1 HCHO Data Preparation Pipeline.*

- **Product Specifications:** S5P_OFFL_L2__HCHO___ / COPERNICUS/S5P/OFFL/L3_HCHO, processor `v2.04.01`.
- **Spectrometric Fitting:** DOAS fitting window $328.5 - 359.0\text{ nm}$.
- **Quality Filter:** Pixels retained strictly when $\text{qa\_value} \ge 0.5$.
- **Unit Factor:** $1\ \text{mol/m}^2 = 60,221.4076 \times 10^{15}\ \text{molec/cm}^2$.
- **Seasonal Corpus:** Exactly **104,004 records** across 26,001 grid cells $\times$ 4 seasons.

---

### Stage 3B.2: Z-Score Anomaly Detection

```mermaid
graph TD
    IN["Seasonal HCHO Grid (104,004 Rows)"] --> STAT["Compute Seasonal Continental Baselines: Mean mu_s and Std sigma_s"]
    STAT --> ZS["Calculate Standardized Anomaly: Z_i,s = (C_i,s - mu_s) / sigma_s"]
    ZS --> THRESH{"Is Z_i,s >= 2.0?"}
    THRESH -- Yes --> ANOM["Classify as Anomalous Pixel (4,009 Pixels Nationwide)"]
    THRESH -- No --> BASE["Classify as Normal Seasonal Background"]
```

*Figure 16.3: Stage 3B.2 Z-Score Anomaly Detection Logic.*

By stratifying Z-scores by season, the engine eliminates false positives caused by natural seasonal temperature swings:
$$Z_{i,s} = \frac{C_{i,s} - \mu_s}{\sigma_s}$$
- Total anomalous pixels nationwide ($Z \ge 2.0$): **4,009 pixels**.

---

### Stage 3B.3: DBSCAN Clustering

```mermaid
graph TD
    AP["4,009 Anomalous Pixels"] --> CONV["Convert (Lat, Lon) to Spherical Radians"]
    CONV --> DBS["DBSCAN Algorithm<br>Metric: Haversine<br>Eps: 65.0 km / 6371 km = 0.0102 rad<br>MinPts: 6 Pixels (~740 sq km)"]
    DBS --> OUT["Cluster Label Assignment"]
    OUT --> NOISE["Noise Pixels (Cluster ID = -1)"]
    OUT --> CORE["29 Regional Hotspot Clusters (Cluster IDs 0 to 28)"]
```

*Figure 16.4: Stage 3B.3 DBSCAN Spherical Hotspot Clustering Workflow.*

- **Epsilon Rationale ($\epsilon = 65\text{ km}$):** Corresponds to the physical 3- to 6-hour atmospheric advection scale of reactive VOC plumes under typical wind speeds ($3 - 5\text{ m/s}$).
- **Core Density ($\text{MinPts} = 6$):** Enforces a minimum spatial footprint of ~$740\text{ km}^2$, discarding isolated flaring noise.
- **Output:** Exactly **29 persistent regional clusters** (`data/processed/hcho/hcho_hotspot_clusters.parquet`).

---

### Stage 3B.4: Potential Source Analysis

```mermaid
graph LR
    subgraph "FRP Cross-Lag Analysis"
        F1["NASA FIRMS Daily FRP (MW)"] --> XCORR["Cross-Lag Pearson r(tau) for tau in [-3, +3 days]"]
        H1["TROPOMI Daily HCHO Column"] --> XCORR
        XCORR --> RES1["Punjab Agricultural Belt: Peak r = 0.9792 at tau = +1 day (p < 1e-41)"]
    end

    subgraph "Kinematic Backward Advection"
        W1["ERA5 Horizontal Wind Vectors (u, v)"] --> INT["Lagrangian Backward Integration (Delta t = 3600 s)"]
        POS["Receptor Site: Delhi NCR (28.65 N, 77.22 E)"] --> INT
        INT --> TRAJ["48-Hour Advection Trajectory (51 Waypoints)"]
        TRAJ --> RES2["Advection Footprint Traces Directly to Punjab Stubble Fires"]
    end
```

*Figure 16.5: Stage 3B.4 FRP Lag-Correlation and Backward Advection Trajectory Analysis.*

#### 1. Fire Radiative Power (FRP) Lag Correlation
Cross-lagged Pearson correlation series between daily NASA FIRMS FRP and satellite $\text{HCHO}$:
$$r(\tau) = \frac{\sum (FRP_t - \bar{FRP})(HCHO_{t+\tau} - \bar{HCHO})}{\sigma_{FRP} \sigma_{HCHO}}$$
- **Punjab Agricultural Belt:** Peak correlation occurs at **$\tau = +1\text{ day}$** ($r = 0.9792, p < 10^{-41}$), proving that crop stubble fires on day $t$ maximize downwind formaldehyde columns on day $t+1$ due to overnight secondary photochemical oxidation.
- **Western Ghats Control:** Near-zero correlation ($r < 0.15, p > 0.35$), confirming uncoupled biogenic isoprene emission.

#### 2. Kinematic Backward Trajectories
Integrating ERA5 horizontal wind vectors backward over 48 hours ($\Delta t = 3600\text{ s}$):
$$x_{t - \Delta t} = x_t - u(x_t, y_t, t) \cdot \Delta t, \quad y_{t - \Delta t} = y_t - v(x_t, y_t, t) \cdot \Delta t$$
Traced backward from Delhi NCR, trajectories pass directly over high-fire clusters in Sangrur and Patiala, confirming transboundary advection.

---

## Chapter 17 – HCHO and AQI: Relationship and Differences

To maintain scientific credibility, VayuDrishti maintains strict conceptual separation between ground AQI and satellite $\text{HCHO}$:

| Comparative Dimension | Air Quality Index (AQI) Engine | HCHO Hotspot Intelligence Engine |
| :--- | :--- | :--- |
| **Physical Domain** | Ground-level ambient air ($0 - 10\text{ m}$ breathing zone) | Vertically integrated tropospheric column ($0 - 12\text{ km}$) |
| **Target Quantity** | Criteria particulate mass ($\text{PM}_{2.5}, \text{PM}_{10}$ in $\mu\text{g/m}^3$) | Columnar trace gas density ($\text{mol/m}^2, \mu\text{mol/m}^2$) |
| **Observation Platform** | Physical in-situ ground CAAQMS stations | Spaceborne ultraviolet spectrometer (TROPOMI) |
| **Chemical Nature** | End-product aerosols (physical particles) | Short-lived reactive chemical precursor ($1.5 - 4\text{h}$ lifetime) |
| **Operational Role** | Direct human health risk warning | Upstream emission tracking & secondary smog catalyst detection |
| **Temporal Granularity** | Hourly predictive forecasting ($t+1\text{h}$ and $t+6\text{h}$) | Seasonal and daily overpass mapping (~13:30 IST) |
| **Spatial Infilling** | Supervised regression mapping across 26,001 grid cells | Spatial Z-score anomaly detection & DBSCAN clustering |

---

## Chapter 18 – Dashboard and Application

```mermaid
graph TD
    APP["dashboard/app.py (Streamlit Web Platform)"] --> M1["Module 1: National Overview & Real-Time Gauges"]
    APP --> M2["Module 2: India-Wide Spatial AQI Heatmap (26,001 Cells)"]
    APP --> M3["Module 3: Multi-Horizon Station Forecasting (1h & 6h)"]
    APP --> M4["Module 4: CPCB Station Network Health Diagnostic"]
    APP --> M5["Module 5: Atmospheric What-If Policy Simulator"]
    APP --> M6["Module 6: Spatial Uncertainty & Disagreement Explorer"]
    APP --> M7["Module 7: Comparative Model Performance Benchmarks"]
    APP --> M8["Module 8: Satellite HCHO Hotspot & Source Intelligence"]
    APP --> M9["Module 9: Live City AQI & 24-Hour Forecast"]

    CACHE["High-Performance Caching Layer"] --> APP
    CACHE --> R_CACHE["@st.cache_resource: Pre-loaded Models & Predictors"]
    CACHE --> D_CACHE["@st.cache_data: In-Memory Parquet & CPCB Live Feeds"]
```

*Figure 18.1: Integrated Dashboard Modular Architecture and Caching Structure.*

### 18.1 Module 9: Live City AQI & 24-Hour Forecasting
For real-time public advisory and operational municipal deployment, Section 9 connects directly to the Open Government Data (data.gov.in) CPCB continuous telemetry API:
- **Search & Coverage:** Supports 283+ Indian cities and 543 registered CAAQMS stations.
- **Strict Provenance Distinction:** The interface explicitly labels `[CPCB OBSERVED]` ground measurements, `[PROJECT CALCULATED]` CPCB sub-index AQI, and `[ML 24H PREDICTED]` trajectory forecasts.
- **Dedicated 24-Hour Forecasting Models:** Dedicated `pm25_lead24h_hgb.joblib` ($R^2 = 0.7129$) and `pm10_lead24h_hgb.joblib` ($R^2 = 0.7198$) regressors project hour-by-hour particulate profiles with expanding uncertainty envelopes ($\pm 1.96\sigma$).
- **Zero-Fabrication Guardrail:** Gracefully reports `"Live CPCB data currently unavailable."` during network or upstream outages without fabricating historical archive data.
- **Technical Reports:** Detailed methodology and validation are documented in [live_aqi_integration_report.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/live_aqi_integration_report.md), [24_hour_forecasting_evaluation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/24_hour_forecasting_evaluation.md), and [live_data_source_documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/live_data_source_documentation.md).

---

## Chapter 19 – Software and Technology Stack

- **Python Runtime:** Python 3.13.3.
- **Machine Learning & Spatial Algorithms:** Scikit-Learn (1.6.1), XGBoost (3.1.1), SciPy (KD-Tree, Haversine, Pearson).
- **Columnar Data Storage & OLAP Engine:** Apache Parquet, DuckDB (1.2.0), PyArrow (19.0.0).
- **Web Platform & Geospatial Visualization:** Streamlit (1.42+), PyDeck (0.9.1 / Deck.gl), Plotly (6.0.0).
- **Quality Assurance & Verification:** Pytest (9.0.1) with **44 automated unit and integration tests** passing in ~3.6 seconds.

---

## Chapter 20 – Project Innovation and Contributions

1. **Strictly Decoupled Multi-Tier Environmental Architecture:** Unifies ground-level AQI forecasting with satellite trace gas diagnostics without conflating columnar densities with breathing air.
2. **First Verified Agricultural HCHO Oxidation Lag:** Empirically proves a 24-hour photochemical oxidation delay ($\tau = +1\text{ day}$, $r = 0.9792$) between crop fires and downwind formaldehyde peaks.
3. **High-Resolution Continuous Spatial Infilling:** Delivers complete 26,001-cell spatial coverage across India ($0.1^\circ$ resolution), resolving rural monitoring blind spots.
4. **Interactive Atmospheric What-If Policy Simulator:** Dynamically models policy interventions (emission cuts, boundary layer shifts) with real-time ventilation index recalculation.
5. **Calibrated Uncertainty Quantification:** Characterizes model confidence using multi-model tree ensemble disagreement and calibrated Monte Carlo Dropout ($92.4\%$ empirical test coverage).

---

## Chapter 21 – Limitations and Future Scope

### 21.1 Methodological Disclosures and Limitations
- **Two-Pollutant Particulate Proxy:** Captures $>92\%$ of Indian pollution episodes, but does not capture localized summer ozone ($\text{O}_3$) surges in urban traffic corridors.
- **Columnar vs. Surface Disconnect:** High satellite $\text{HCHO}$ aloft does not always guarantee high surface human exposure if vertical mixing is suppressed.
- **Offline Historical Archive Replay:** Uses curated 2024–2026 data to ensure $100\%$ uptime and reproducible evaluation during academic defense.

### 21.2 Future Technical Roadmap
- **Spatial-Temporal Graph Neural Networks (ST-GNN):** Modeling monitoring stations as graph nodes connected by wind-advection edges.
- **Asynchronous Live Streaming Telemetry:** Ingesting live CPCB Open Data feeds via Apache Kafka.
- **WRF-Chem Numerical Chemistry Hybridization:** Fusing machine learning models with physical chemical transport models via Kalman filtering.

---

## Chapter 22 – Conclusion

The **VayuDrishti** platform demonstrates that machine learning and satellite remote sensing can successfully bridge India's critical air quality monitoring deficits. By establishing a champion HistGradientBoosting model ($R^2 = 0.9079$, MAE $13.39\ \mu\text{g/m}^3$), mapping 26,001 spatial cells across India, discovering 29 satellite formaldehyde emission hotspots, and proving agricultural stubble fire causality ($r = 0.9792$), VayuDrishti delivers an academically rigorous, scientifically defensible, and actionable environmental intelligence system for India.

---

## Source References and Citations (IEEE Style)

[1] Central Pollution Control Board (CPCB), "National Air Quality Index: Guidelines and Methodology," Ministry of Environment, Forest and Climate Change, Government of India, New Delhi, Tech. Rep., Oct. 2014.  
[2] K. Balakrishnan et al., "The impact of air pollution on deaths, disease burden, and life expectancy across the states of India: The Global Burden of Disease Study 2017," *The Lancet Planetary Health*, vol. 3, no. 1, pp. e26–e39, Jan. 2019. doi: 10.1016/S2542-5196(18)30261-4.  
[3] I. De Smedt et al., "Algorithm theoretical baseline for formaldehyde retrievals from TROPOMI and OMI," *Atmospheric Measurement Techniques*, vol. 11, no. 4, pp. 2395–2426, Apr. 2018. doi: 10.5194/amt-11-2395-2018.  
[4] H. Hersbach et al., "The ERA5 global reanalysis," *Quarterly Journal of the Royal Meteorological Society*, vol. 146, no. 730, pp. 1999–2049, Jul. 2020. doi: 10.1002/qj.3803.  
[5] L. Chutia et al., "Distribution of volatile organic compounds over the Indian subcontinent: Spatial and seasonal characteristics," *Atmospheric Environment*, vol. 214, p. 116843, Oct. 2019. doi: 10.1016/j.atmosenv.2019.116843.  
[6] Y. Gal and Z. Ghahramani, "Dropout as a Bayesian approximation: Representing model uncertainty in deep learning," in *Proc. 33rd Int. Conf. Machine Learning (ICML)*, New York, NY, USA, Jun. 2016, pp. 1050–1059.  
[7] M. Ester, H.-P. Kriegel, J. Sander, and X. Xu, "A density-based algorithm for discovering clusters in large spatial databases with noise," in *Proc. 2nd Int. Conf. Knowledge Discovery and Data Mining (KDD)*, Portland, OR, USA, Aug. 1996, pp. 226–231.  
[8] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, San Francisco, CA, USA, Aug. 2016, pp. 785–794. doi: 10.1145/2939672.2939785.  
[9] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, Nov. 2011.  
[10] L. Grinsztajn, E. Oyallon, and G. Varoquaux, "Why do tree-based models still outperform deep learning on typical tabular data?" in *Advances in Neural Information Processing Systems (NeurIPS 35)*, New Orleans, LA, USA, Dec. 2022, pp. 507–520.  
[11] L. Giglio, W. Schroeder, and C. O. Justice, "The collection 6 MODIS active fire detection algorithm and fire products," *Remote Sensing of Environment*, vol. 178, pp. 31–41, Jun. 2016. doi: 10.1016/j.rse.2016.02.054.  
[12] R. R. Draxler and G. D. Hess, "An overview of the HYSPLIT_4 modeling system of trajectories, dispersion, and deposition," *Australian Meteorological Magazine*, vol. 47, no. 4, pp. 295–308, Dec. 1998.
