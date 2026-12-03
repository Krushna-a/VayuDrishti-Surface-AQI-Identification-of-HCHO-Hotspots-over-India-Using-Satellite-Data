# Ground-Truth Multi-Source Dataset Integration Plan

**Audit & Plan Date:** November 16, 2026  
**Auditor:** Antigravity Data Platform Agent  
**Goal:** Mathematically and physically sound alignment of point-based ground observations (CPCB), satellite columnar observations (INSAT-3DR AOD), numerical weather reanalysis (Meteorological), and static terrestrial rasters (DEM, LULC, WorldPop).  
**Status:** Approved for Implementation | Model Training Deferred

---

## 1. Multi-Source Integration Architecture

The predictive modeling architecture integrates four heterogeneous data modalities:

```mermaid
graph TD
    subgraph S1 [Ground-Truth Sensors]
        CPCB[CPCB Point Monitors - 543 stations]
        CPCB_Obs[15-min / Hourly Continuous Pollutants]
    end

    subgraph S2 [Satellite Remote Sensing]
        INSAT[INSAT-3DR L2G AOD]
        AOD_Obs[~13:15 & ~13:45 IST Overpasses - 0.1 deg Grid]
    end

    subgraph S3 [Meteorological Reanalysis]
        Meteo[Daily Reanalysis - 13:30 IST - 0.1 deg Grid]
        Meteo_Vars[Temp, RH, Wind Speed, Rainfall, PBL Height]
    end

    subgraph S4 [Static Geospatial Baselines]
        Geo[Geographical Features ML - 2025 - 0.1 deg Grid]
        Geo_Vars[Elevation, NDVI, LULC Class, Pop Density]
    end

    CPCB -->|Haversine KDTree| XWALK[Spatial Crosswalk Table]
    XWALK -->|Match station to nearest grid cell| JOIN_GEO[Join Static Geo Features]
    Geo --> JOIN_GEO

    JOIN_GEO --> TIME_SYNC[Temporal Alignment Engine]
    CPCB_Obs --> TIME_SYNC
    AOD_Obs --> TIME_SYNC
    Meteo --> TIME_SYNC

    TIME_SYNC --> FEAT_STORE[Unified Feature Store: data/processed/master_features.parquet]
```

---

## 2. Spatial Alignment Strategy: Geodesic Haversine Crosswalk

### 2.1 Theoretical Formulation

Ground stations are distributed irregularly across urban and industrial centers as discrete coordinate tuples $(lat_s, lon_s)$. In contrast, our satellite AOD, meteorological reanalysis, and geophysical features exist on a regular $0.1^\circ \times 0.1^\circ$ onshore grid $G = \{(lat_g, lon_g)\}_{g=1}^{26,001}$.

For each station $s$, we identify its corresponding environmental grid cell $g^*(s)$ by minimizing the great-circle Haversine distance:

$$d(s, g) = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{lat_g - lat_s}{2}\right) + \cos(lat_s)\cos(lat_g)\sin^2\left(\frac{lon_g - lon_s}{2}\right)} \right)$$

$$g^*(s) = \arg\min_{g \in G} d(s, g)$$

where $R = 6,371.0\text{ km}$ is Earth's mean spherical radius.

### 2.2 Preservation of Station Identity

To prevent loss of hyper-local spatial context:
1. **Never Overwrite Station Coordinates:** Both $(lat_s, lon_s)$ (true monitor location) and $(lat_g, lon_g)$ (environmental grid centroid) are preserved as distinct columns.
2. **Record Matching Distance:** The exact distance $d(s, g^*)$ in kilometers is permanently stored in the crosswalk table:
   [`data/raw/cpcb/station_grid_crosswalk.parquet`](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/cpcb/station_grid_crosswalk.parquet).
3. **Distance Gating:** If $d(s, g^*) > 15\text{ km}$ (e.g., in isolated high-altitude Himalayan valley pockets), the observation is flagged for localized spatial degradation.

---

## 3. Temporal Alignment & Time-Scale Distinction

A critical architectural pitfall in environmental machine learning is conflating point-in-time measurements with coarse daily aggregations. Our data sources operate on fundamentally different temporal scales:

| Modality | Temporal Granularity | Measurement Mechanism | Physical Interpretation |
| :--- | :--- | :--- | :--- |
| **CPCB Observations** | $15$-minute / $1$-hour | In-situ gas analyzer & BAM | Near-surface ambient pollutant concentration at ground breathing level |
| **Meteorological Data** | Daily regular ($13:30\text{ IST}$) | Reanalysis model snapshot | Midday synoptic weather state and boundary-layer ventilation capacity |
| **INSAT-3DR AOD** | Two daytime passes (~$13:15$ & ~$13:45\text{ IST}$) | Top-of-Atmosphere (TOA) spectral radiance inversion | Column-integrated aerosol extinction from ground to top of troposphere |
| **Geographical Features**| Static baseline (Year 2025) | Satellite raster extraction | Local terrain slope, urbanization density, and surface vegetative roughness |

### Strict Operational Rule
> [!IMPORTANT]
> **Daily environmental inputs must never be represented as actual hourly weather conditions.** 
> The daily meteorological reanalysis at $13:30\text{ IST}$ ($08:00\text{ UTC}$) reflects daytime thermal boundary layer conditions (peak planetary boundary layer height). When training models on hourly ground pollution, daily meteorological variables must be explicitly treated as **daily background synoptic drivers**, not instantaneous local micro-weather.

---

## 4. Multi-Tier Predictive Modeling Paradigms

To respect physical time scales while maximizing data utility, three decoupled integration paradigms are established:

### Paradigm A: Midday Co-incident Snapshot Model (Strict Physical Validation)
* **Target ($y$):** Hourly ground $\text{PM}_{2.5}$ / $\text{PM}_{10}$ observed between $13:00$ and $14:00\text{ IST}$.
* **Satellite Predictors ($X_{aod}$):** Midday mean INSAT-3DR AOD:
  $$\overline{\text{AOD}}_{g, d} = \frac{1}{K}\sum_{k} \text{AOD}_{g, d, k} \quad (k \in \{\text{Pass 1, Pass 2}\})$$
* **Meteorological Predictors ($X_{met}$):** Exact co-incident daily $13:30\text{ IST}$ values (Temperature, RH, Wind Speed, Rainfall, PBL Height).
* **Geographical Predictors ($X_{geo}$):** Elevation, NDVI, LULC class, Population Density.
* **Advantage:** Maximum physical synchronization. Directly models the classic semi-empirical physics equation:
  $$\text{PM}_{2.5} \approx \frac{\text{AOD}}{\text{PBL\_Height} \cdot f(\text{RH})}$$

### Paradigm B: 24-Hour Daily Average Model (Public Health & Regulatory AQI)
* **Target ($y$):** Regulatory $24$-hour average $\text{PM}_{2.5}$, $\text{PM}_{10}$, or National AQI index.
* **Satellite Predictors ($X_{aod}$):** Daytime clear-sky AOD observation(s) as a proxy for daytime aerosol loading.
* **Meteorological Predictors ($X_{met}$):** Midday weather reanalysis acting as daily ventilation index.
* **Geographical Predictors ($X_{geo}$):** Static cell attributes.

### Paradigm C: Hourly Nowcasting Model with External Hourly Weather
* **Target ($y$):** All-day continuous hourly ground pollution ($24$ hours).
* **Investigation of Hourly Weather:** When continuous 24-hour weather is required, legitimate external hourly meteorological data (e.g., ECMWF ERA5 hourly via Copernicus CDS API or IMD automated weather station network) can be acquired to provide genuine hour-by-hour temperature, relative humidity, and surface wind fields.

---

## 5. Implementation Roadmap & Verification Gates

```mermaid
flowchart TD
    G1[Gate 1: Audit & Ingestion] -->|PASSED| G2[Gate 2: Pilot Validation & Schema Compliance]
    G2 -->|PASSED| G3[Gate 3: Crosswalk & Spatial Linking]
    G3 -->|PASSED| G4[Gate 4: Preprocessing & Feature Engineering]
    G4 -->|PENDING USER APPROVAL| G5[Gate 5: Model Training]

    style G1 fill:#4CAF50,stroke:#388E3C,color:#fff
    style G2 fill:#4CAF50,stroke:#388E3C,color:#fff
    style G3 fill:#4CAF50,stroke:#388E3C,color:#fff
    style G4 fill:#2196F3,stroke:#1976D2,color:#fff
    style G5 fill:#FF9800,stroke:#F57C00,color:#fff
```

1. **Step 1 (Completed):** Raw dataset audit and CPCB station inventory (`543` stations cataloged).
2. **Step 2 (Completed):** Data access pilot executed; repeatability and multi-pollutant integrity verified.
3. **Step 3 (Completed):** Spatial crosswalk generated with median distance $4.24\text{ km}$.
4. **Step 4 (Next Phase):** Feature engineering pipeline (`src/features/`) to construct the aligned master dataset in `data/processed/master_features.parquet`.
5. **Step 5 (Deferred):** Model baseline training (LightGBM, CatBoost, Multi-Layer Perceptrons) will only begin after the integrated feature store is fully validated.
