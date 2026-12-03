# VayuDrishti: AQI Data Collection and Preprocessing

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
  $$\text{PM}_{2.5} \in [0, 999.0]\ \mu\text{g/m}^3, \quad \text{PM}_{10} \in [0, 1500.0]\ \mu\text{g/m}^3$$

---

## 3. High-Resolution Meteorological and Satellite Reanalysis

### 3.1 ERA5 Reanalysis Meteorological Fields
Surface meteorological parameters were extracted from the ECMWF ERA5 atmospheric reanalysis archive (24,336,936 records), spanning hourly intervals over India:
1. **Surface Temperature ($T$, $^{\circ}\text{C}$):** Governs atmospheric reaction kinetics and boundary layer stability.
2. **Relative Humidity ($RH$, $\%$):** Controls aerosol hygroscopic growth (particles swell in humid air, increasing light scattering).
3. **Wind Speed ($WS$, $\text{m/s}$):** Direct driver of mechanical pollutant dispersion and advection.
4. **Surface Rainfall ($P$, $\text{mm}$):** Primary mechanism for wet scavenging and atmospheric aerosol washout.
5. **Planetary Boundary Layer Height ($PBLH$, $\text{m}$):** Defines the atmospheric mixing volume. When $PBLH$ collapses below $300\text{ m}$, ground pollutants become severely concentrated.

### 3.2 Derived Atmospheric Quantities
To provide the machine learning models with direct physical indices, two key secondary quantities were computed:
1. **Ventilation Index ($VI$):** The product of boundary layer height and horizontal wind speed, measuring atmospheric flushing capacity:
   $$VI = PBLH \times WS \quad (\text{m}^2/\text{s})$$
2. **Dew Point Temperature Approximation ($T_{dew}$):** Derived via the Magnus-Tetens relationship:
   $$T_{dew} \approx T - \left(\frac{100 - RH}{5}\right)$$

### 3.3 Satellite Aerosol Optical Depth (AOD)
Aerosol Optical Depth at $550\text{ nm}$ was sourced from MODIS Aqua/Terra and INSAT-3D reanalysis (19,965,209 rows). AOD represents the vertically integrated extinction of light by aerosols across the atmospheric column. While related to particulate matter, AOD reflects total columnar loading rather than ground-level breathing concentrations.

---

## 4. Spatial Matching: KD-Tree Nearest Neighbor Crosswalk

Ground stations do not sit precisely at ERA5 or satellite grid cell centers. To map each CPCB station to its corresponding meteorological, satellite, and geographical cells without spatial distortion, we implemented a spherical distance crosswalk using a **Scipy KD-Tree with Haversine distance weighting**:

$$\Delta\sigma = 2 \arcsin \sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1 \cos\phi_2 \sin^2\left(\frac{\Delta\lambda}{2}\right)}$$
$$d = R_{\text{earth}} \cdot \Delta\sigma \quad (R_{\text{earth}} \approx 6371.0\text{ km})$$

The nearest cell centers within a maximum distance radius of $15.0\text{ km}$ were linked, yielding the verified crosswalk table `data/raw/cpcb/station_grid_crosswalk.parquet` (543 mapped stations).

---

## 5. Handling Missing Values and Data Leakage Prevention

### 5.1 Temporal Split and Forward-Filling Policy
Environmental sensors experience transient data dropouts. Missing observations were handled using strict temporal rules to eliminate **data leakage**:
- Forward-filling ($ffill$) was restricted to a maximum window of 3 consecutive hours ($limit=3$). Gaps exceeding 3 hours were retained as missing and handled directly by modern gradient boosting algorithms (`HistGradientBoostingRegressor` natively supports `NaN` values via specialized missing-value tree routing).
- **Strictly No Backward-Filling:** Backward-filling ($bfill$) was prohibited because back-filling propagates future observations into past timestamps, creating severe temporal leakage.
- **Median Imputation on Standardized Splits:** For models requiring dense numerical arrays (e.g., Ridge Regression, CNN-LSTM), missing values were imputed using `SimpleImputer(strategy='median')`. The imputer was fitted **exclusively on the training partition** ($t < \text{mid-2025}$) and subsequently applied to validation and test partitions without refitting.

---

## 6. Official CPCB AQI Calculation Methodology

The Indian National Air Quality Index (AQI) converts raw pollutant concentrations into a dimensionless index ($0 - 500$) based on piecewise linear interpolation across predefined health sub-index breakpoints:

$$I_p = I_{lo} + \frac{I_{hi} - I_{lo}}{B_{hi} - B_{lo}} (C_p - B_{lo})$$

Where:
- $C_p$ is the observed pollutant concentration.
- $B_{lo}, B_{hi}$ are the lower and upper concentration breakpoints for the corresponding category.
- $I_{lo}, I_{hi}$ are the lower and upper sub-index values for the category.

### 6.1 CPCB Particulate Breakpoint Table

| Category | AQI Range ($I$) | $\text{PM}_{2.5}$ Breakpoint ($24\text{h avg, } \mu\text{g/m}^3$) | $\text{PM}_{10}$ Breakpoint ($24\text{h avg, } \mu\text{g/m}^3$) |
| :--- | :--- | :--- | :--- |
| **Good** | $0 - 50$ | $0 - 30$ | $0 - 50$ |
| **Satisfactory** | $51 - 100$ | $31 - 60$ | $51 - 100$ |
| **Moderate** | $101 - 200$ | $61 - 90$ | $101 - 250$ |
| **Poor** | $201 - 300$ | $91 - 120$ | $251 - 350$ |
| **Very Poor** | $301 - 400$ | $121 - 250$ | $351 - 430$ |
| **Severe** | $401 - 500$ | $250+$ | $430+$ |

### 6.2 Overall AQI Aggregation
The overall AQI is governed by the maximum sub-index across all monitored criteria pollutants:
$$AQI = \max(I_1, I_2, \dots, I_n)$$
In VayuDrishti, given the high data reliability of particulate monitors, the operational AQI is calculated as:
$$AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$$
