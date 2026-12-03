import os

def write_doc(rel_path, content):
    full_path = os.path.join(r'd:\Third Year\ML\Course Project\India_AQI_Prediction', rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')
    print(f'Wrote {rel_path} ({len(content):,} characters)')

# Part 1: Chapters 1 to 8

ch1_to_8 = r"""# VayuDrishti (वायु दृष्टि): India-Wide Hourly Air Quality Prediction and HCHO Hotspot Intelligence System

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

The two analytical engines are integrated into a high-performance Streamlit web platform featuring GPU-accelerated PyDeck 3D maps, an interactive **Atmospheric What-If Simulator**, and **Spatial Uncertainty Maps** derived from tree ensemble disagreement and calibrated Monte Carlo Dropout ($92.4\%$ empirical test coverage). The entire software system is validated by **36 automated unit and integration tests**.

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
"""

write_doc("scratch/master_doc_part1.md", ch1_to_8)
