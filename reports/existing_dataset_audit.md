# Existing Dataset Audit Report: India AQI Prediction

**Audit Date:** November 16, 2026  
**Auditor:** Antigravity Data Platform Agent  
**Directory Inspected:** `data/raw/existing_datasets/`  
**Status:** Audit Completed | Ready for Preprocessing Design (Model Training Deferred)

---

## Executive Summary

An exhaustive technical audit was conducted on all Parquet files located in `data/raw/existing_datasets/`. 

The folder contains **four distinct core datasets** (along with an exact binary duplicate created during cloud synchronization recovery):
1. **`AOD_India_2024_2026.parquet`** — Multi-year satellite Aerosol Optical Depth (AOD) observations from INSAT-3DR Imager (Level-2G).
2. **`Geographical_Features_India_2025_Full.parquet`** — Static baseline geospatial and demographic features (elevation, population count, population density, NDVI, LULC class, name, and source) for the Indian landmass (base year 2025).
3. **`Geographical_Features_India_2025_ML.parquet`** — Curated, model-ready numeric subset of the baseline geographical features.
4. **`Meteorological_2024_2026_Long.parquet`** — Daily meteorological reanalysis parameters (temperature, relative humidity, wind speed, rainfall, PBL height) across India.
   *(Note: `Meteorological_2024_2026_Long (1788502451815).parquet` was identified as an identical duplicate copy created during Google Drive lost-and-found recovery, confirmed via SHA-256 hash match).*

### Key Architectural Findings

* **100% Shared Spatial Grid:** All four datasets are aligned to the **exact same 26,001 geographic coordinates** spanning the Indian landmass ($6.85^\circ\text{N} \le \text{lat} \le 35.05^\circ\text{N}$, $68.25^\circ\text{E} \le \text{lon} \le 97.25^\circ\text{E}$) on an approximate $0.1^\circ \times 0.1^\circ$ (~10 km) regular grid. There is zero coordinate disparity across datasets.
* **Temporal Alignment:** Both dynamic datasets (`AOD` and `Meteorological`) span the exact same 936 calendar days from **January 1, 2024 to August 16, 2026**. Meteorological readings are recorded daily at **13:30:00 IST (08:00 UTC)**, exactly bisecting the two daily daytime INSAT-3DR satellite scans at **~13:15 IST** (07:45 UTC) and **~13:45 IST** (08:15 UTC).
* **Missing Value Profile:** None of the files contain explicit null or NaN values ($0.00\%$ missingness in stored Parquet columns). In `AOD`, missingness manifests structurally as missing retrieval rows (due to cloud screening and sensor quality masking), giving a $46.21\%$ temporal point coverage across the 936-day period.
* **Station IDs:** No ground monitoring station IDs (e.g., CPCB / CAAQMS station identifiers) are present in any of the four datasets. All datasets represent spatially gridded satellite, reanalysis, and raster extractions.
* **Joinability:** The datasets can be joined seamlessly using composite spatial keys `(latitude, longitude)` and temporal date keys `CAST(timestamp_utc AS DATE)`.

---

## Detailed Audit: Dataset-by-Dataset

---

### 1. `AOD_India_2024_2026.parquet`

* **File Path:** `data/raw/existing_datasets/AOD_India_2024_2026.parquet`
* **File Size:** $70,533,224$ bytes (~$67.27$ MB)
* **Total Rows:** $19,965,209$ rows
* **Total Columns:** $7$ columns
* **Data Domain:** Satellite remote sensing; INSAT-3DR Imager Level-2G Aerosol Optical Depth ($0.1^\circ$ resolution, $550\text{ nm}$).

#### 1.1 Schema and Column Types

| Column Name | Physical Data Type | Logical / Arrow Type | Null Count | Null % | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `timestamp_utc` | `INT64` | `TIMESTAMP(TIMEZONE='UTC', unit=us)` | $0$ | $0.00\%$ | Satellite scan start timestamp (UTC/IST converted) |
| `acquisition_end_utc` | `INT64` | `TIMESTAMP(TIMEZONE='UTC', unit=us)` | $0$ | $0.00\%$ | Satellite scan completion timestamp |
| `latitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center latitude ($^\circ\text{N}$) |
| `longitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center longitude ($^\circ\text{E}$) |
| `AOD` | `FLOAT` | `Float32` | $0$ | $0.00\%$ | Dimensionless Aerosol Optical Depth at $550\text{ nm}$ |
| `source_file` | `BYTE_ARRAY` | `VARCHAR` | $0$ | $0.00\%$ | Raw HDF5 product filename from ISRO / MOSDAC |
| `year` | `INT64` | `Int64` | $0$ | $0.00\%$ | Calendar year ($2024$, $2025$, or $2026$) |

#### 1.2 First Five Rows

| Row | `timestamp_utc` | `acquisition_end_utc` | `latitude` | `longitude` | `AOD` | `source_file` | `year` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `2024-01-01 13:15:32+05:30` | `2024-01-01 13:42:26+05:30` | $9.15$ | $77.65$ | $2.230930$ | `3RIMG_01JAN2024_0745_L2G_AOD_V02R00.h5` | $2024$ |
| **1** | `2024-01-01 13:15:32+05:30` | `2024-01-01 13:42:26+05:30` | $9.25$ | $78.75$ | $1.907551$ | `3RIMG_01JAN2024_0745_L2G_AOD_V02R00.h5` | $2024$ |
| **2** | `2024-01-01 13:15:32+05:30` | `2024-01-01 13:42:26+05:30` | $9.35$ | $77.05$ | $2.748308$ | `3RIMG_01JAN2024_0745_L2G_AOD_V02R00.h5` | $2024$ |
| **3** | `2024-01-01 13:15:32+05:30` | `2024-01-01 13:42:26+05:30` | $9.35$ | $77.15$ | $2.575728$ | `3RIMG_01JAN2024_0745_L2G_AOD_V02R00.h5` | $2024$ |
| **4** | `2024-01-01 13:15:32+05:30` | `2024-01-01 13:42:26+05:30` | $9.35$ | $78.75$ | $0.989188$ | `3RIMG_01JAN2024_0745_L2G_AOD_V02R00.h5` | $2024$ |

#### 1.3 Date Range and Temporal Profile

* **Earliest Timestamp (`timestamp_utc`):** `2024-01-01 13:15:32+05:30` (January 1, 2024, 07:45:32 UTC)
* **Latest Timestamp (`timestamp_utc`):** `2026-08-16 13:45:30+05:30` (August 16, 2026, 08:15:30 UTC)
* **Calendar Days Spanned:** $936$ consecutive days
* **Distinct Timestamps:** $1,860$ discrete acquisition scan times
* **Scan Schedule per Day:** Two diurnal passes corresponding to INSAT-3DR routine daytime imaging cycles:
  1. **Slot 1 (07:45 UTC / ~13:15 IST):** Starts ~13:15:32 to 13:15:36 IST, finishes ~13:42:26 IST.
  2. **Slot 2 (08:15 UTC / ~13:45 IST):** Starts ~13:45:30 to 13:45:36 IST, finishes ~14:12:28 IST.
* **Annual Breakdown:**
  * **2024:** $7,218,480$ observations ($36.16\%$)
  * **2025:** $7,674,695$ observations ($38.44\%$)
  * **2026 (Jan 1 – Aug 16):** $5,072,034$ observations ($25.40\%$)

#### 1.4 Geographic Coverage

* **Latitude Range:** $6.85^\circ\text{N}$ to $35.05^\circ\text{N}$ ($276$ distinct latitude steps)
* **Longitude Range:** $68.25^\circ\text{E}$ to $97.25^\circ\text{E}$ ($291$ distinct longitude steps)
* **Unique Coordinate Pairs:** $26,001$ distinct spatial locations
* **Spatial Resolution:** Nominal $0.1^\circ \times 0.1^\circ$ (~$11\text{ km} \times 11\text{ km}$)
* **Region:** Entire sovereign territory and land boundary of India, including peninsular states, Indo-Gangetic Plain, Western/Eastern Ghats, Thar Desert, and Himalayan foothills.

#### 1.5 Missing Values & Value Distributions

* **Explicit Nulls:** $0$ across all rows and columns.
* **AOD Value Range:**
  * Minimum: $0.000001$
  * Maximum: $3.000000$ (upper saturation ceiling in INSAT-3DR L2G product)
  * Mean: $0.616918$
  * Negative or Zero values: $0$
* **Implicit Retrieval Missingness (Cloud Masking):** 
  * Total potential grid-day combinations ($26,001 \times 936$ days): $24,336,936$.
  * Unique grid-days with $\ge 1$ clear-sky AOD retrieval: $11,246,798$ ($46.21\%$ spatial-temporal coverage).
  * Of clear-sky grid-days:
    * $77.52\%$ have $2$ valid scans per day.
    * $22.48\%$ have $1$ valid scan per day.

#### 1.6 Station IDs, Coordinates, and Timestamps

* **Station IDs:** **None**. Gridded satellite product.
* **Coordinates:** Explicitly present as `latitude` and `longitude` (`DOUBLE`).
* **Timestamps:** Explicitly present as `timestamp_utc` and `acquisition_end_utc` (`TIMESTAMP_TZ`).

---

### 2. `Geographical_Features_India_2025_Full.parquet`

* **File Path:** `data/raw/existing_datasets/Geographical_Features_India_2025_Full.parquet`
* **File Size:** $412,053$ bytes (~$402.4$ KB)
* **Total Rows:** $26,001$ rows
* **Total Columns:** $9$ columns
* **Data Domain:** Terrestrial morphology, demographics, vegetation indices, and land cover/land use (LULC) baseline for 2025.

#### 2.1 Schema and Column Types

| Column Name | Physical Data Type | Logical / Arrow Type | Null Count | Null % | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `latitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center latitude ($^\circ\text{N}$) |
| `longitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center longitude ($^\circ\text{E}$) |
| `elevation_m` | `INT64` | `Int64` | $0$ | $0.00\%$ | Digital Elevation Model altitude above sea level (meters) |
| `population_count` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | WorldPop total estimated population within the grid cell |
| `population_density_2025` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Population density projected for 2025 ($\text{people/km}^2$) |
| `NDVI` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Normalized Difference Vegetation Index |
| `LULC_class` | `INT64` | `Int64` | $0$ | $0.00\%$ | Categorical Land Use / Land Cover code ($0$ to $8$) |
| `LULC_source` | `BYTE_ARRAY` | `VARCHAR` | $0$ | $0.00\%$ | Source dataset identifier (`Dynamic World 2025`) |
| `LULC_name` | `BYTE_ARRAY` | `VARCHAR` | $0$ | $0.00\%$ | Human-readable LULC class label |

#### 2.2 First Five Rows

| Row | `latitude` | `longitude` | `elevation_m` | `population_count` | `population_density_2025` | `NDVI` | `LULC_class` | `LULC_source` | `LULC_name` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | $9.15$ | $77.65$ | $125$ | $0.0$ | $0.0$ | $0.312271$ | $4$ | `Dynamic World 2025` | `Crops` |
| **1** | $9.25$ | $78.75$ | $9$ | $0.0$ | $0.0$ | $0.280632$ | $2$ | `Dynamic World 2025` | `Grass` |
| **2** | $9.35$ | $77.05$ | $168$ | $0.0$ | $0.0$ | $0.738202$ | $1$ | `Dynamic World 2025` | `Trees` |
| **3** | $9.35$ | $77.15$ | $1109$ | $0.0$ | $0.0$ | $0.771725$ | $1$ | `Dynamic World 2025` | `Trees` |
| **4** | $9.35$ | $78.75$ | $10$ | $0.0$ | $0.0$ | $0.266533$ | $5$ | `Dynamic World 2025` | `Shrub and scrub` |

#### 2.3 Date Range and Temporal Profile

* **Temporal Type:** **Static spatial features** (representing the 2025 baseline).
* **Timestamps:** No date/timestamp column. Acts as time-invariant spatial features for machine learning.

#### 2.4 Geographic Coverage

* **Latitude Range:** $6.85^\circ\text{N}$ to $35.05^\circ\text{N}$ ($276$ distinct latitude steps)
* **Longitude Range:** $68.25^\circ\text{E}$ to $97.25^\circ\text{E}$ ($291$ distinct longitude steps)
* **Total Grid Points:** Exactly $26,001$ points.

#### 2.5 Value Distributions and Summary Statistics

| Feature | Min | Max | Mean / Breakdown | Note |
| :--- | :--- | :--- | :--- | :--- |
| `elevation_m` | $-8\text{ m}$ | $6,489\text{ m}$ | $534.79\text{ m}$ | $-8\text{ m}$ represents Kuttanad / coastal lagoons; $6489\text{ m}$ represents Greater Himalayas |
| `population_density_2025` | $0.0$ | $87,286.55$ | $458.12\text{ people/km}^2$ | Peak densities correspond to urban centers (Delhi, Mumbai, Kolkata) |
| `NDVI` | $-0.673808$ | $0.917275$ | $0.406350$ | Negative values indicate water/wetlands; $>0.7$ represents dense forest canopy |
| `LULC_class` / `LULC_name` | $0$ to $8$ | $9$ classes | See breakdown below | Source: Google/WRI Dynamic World 2025 |

* **Land Use / Land Cover (LULC) Class Distribution:**
  1. `Crops` (Class 4): $10,462$ points ($40.24\%$)
  2. `Trees` (Class 1): $8,959$ points ($34.46\%$)
  3. `Shrub and scrub` (Class 5): $2,520$ points ($9.69\%$)
  4. `Built` (Class 6): $1,974$ points ($7.59\%$)
  5. `Bare` (Class 7): $807$ points ($3.10\%$)
  6. `Water` (Class 0): $781$ points ($3.00\%$)
  7. `Grass` (Class 2): $242$ points ($0.93\%$)
  8. `Snow and ice` (Class 8): $194$ points ($0.75\%$)
  9. `Flooded vegetation` (Class 3): $62$ points ($0.24\%$)

#### 2.6 Station IDs, Coordinates, and Timestamps

* **Station IDs:** **None**.
* **Coordinates:** Explicitly present as `latitude` and `longitude` (`DOUBLE`).
* **Timestamps:** **None** (static reference dataset).

---

### 3. `Geographical_Features_India_2025_ML.parquet`

* **File Path:** `data/raw/existing_datasets/Geographical_Features_India_2025_ML.parquet`
* **File Size:** $348,234$ bytes (~$340.1$ KB)
* **Total Rows:** $26,001$ rows
* **Total Columns:** $6$ columns
* **Data Domain:** Pre-pruned numerical subset of `Geographical_Features_India_2025_Full.parquet` formatted specifically for direct ingestion into ML estimators (e.g., LightGBM, XGBoost, CatBoost).

#### 3.1 Schema and Column Types

| Column Name | Physical Data Type | Logical / Arrow Type | Null Count | Null % | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `latitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center latitude ($^\circ\text{N}$) |
| `longitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center longitude ($^\circ\text{E}$) |
| `elevation_m` | `INT64` | `Int64` | $0$ | $0.00\%$ | Digital Elevation Model altitude (meters) |
| `NDVI` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Normalized Difference Vegetation Index |
| `LULC_class` | `INT64` | `Int64` | $0$ | $0.00\%$ | Encoded numerical LULC category code |
| `population_density_2025` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Population density ($\text{people/km}^2$) |

#### 3.2 First Five Rows

| Row | `latitude` | `longitude` | `elevation_m` | `NDVI` | `LULC_class` | `population_density_2025` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | $9.15$ | $77.65$ | $125$ | $0.312271$ | $4$ | $0.0$ |
| **1** | $9.25$ | $78.75$ | $9$ | $0.280632$ | $2$ | $0.0$ |
| **2** | $9.35$ | $77.05$ | $168$ | $0.738202$ | $1$ | $0.0$ |
| **3** | $9.35$ | $77.15$ | $1109$ | $0.771725$ | $1$ | $0.0$ |
| **4** | $9.35$ | $78.75$ | $10$ | $0.266533$ | $5$ | $0.0$ |

#### 3.3 Relationship to the `Full` Dataset

* Contains the identical $26,001$ coordinate rows as `Geographical_Features_India_2025_Full.parquet`.
* Omits redundant string metadata (`LULC_source`, `LULC_name`) and collinear raw counts (`population_count`), keeping the normalized intensive variable `population_density_2025`.

#### 3.4 Missing Values, Coverage, and Station IDs

* **Missing Values:** $0$ nulls ($0.00\%$).
* **Coverage:** Identical ($6.85^\circ\text{N} - 35.05^\circ\text{N}$, $68.25^\circ\text{E} - 97.25^\circ\text{E}$).
* **Station IDs:** **None**.
* **Timestamps:** **None**.

---

### 4. `Meteorological_2024_2026_Long.parquet`

* **File Path:** `data/raw/existing_datasets/Meteorological_2024_2026_Long.parquet`
* **File Size:** $386,594,973$ bytes (~$368.69$ MB)
* **Total Rows:** $24,336,936$ rows
* **Total Columns:** $8$ columns
* **Data Domain:** Numerical atmospheric reanalysis parameters (surface and boundary layer weather) on a regular space-time grid.

#### 4.1 Schema and Column Types

| Column Name | Physical Data Type | Logical / Arrow Type | Null Count | Null % | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `latitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center latitude ($^\circ\text{N}$) |
| `longitude` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Grid cell center longitude ($^\circ\text{E}$) |
| `timestamp_utc` | `INT64` | `TIMESTAMP(TIMEZONE='UTC', unit=us)` | $0$ | $0.00\%$ | Observation timestamp (daily 13:30:00 IST / 08:00 UTC) |
| `Temperature` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | $2\text{-meter}$ Air Temperature ($^\circ\text{C}$) |
| `Relative_Humidity` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Surface Relative Humidity ($\%$) |
| `Wind_Speed` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | $10\text{-meter}$ Wind Speed ($\text{m/s}$) |
| `Rainfall` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Total precipitation ($\text{mm}$) |
| `PBL_Height` | `DOUBLE` | `Float64` | $0$ | $0.00\%$ | Planetary Boundary Layer Height ($\text{meters}$) |

#### 4.2 First Five Rows

| Row | `latitude` | `longitude` | `timestamp_utc` | `Temperature` | `Relative_Humidity` | `Wind_Speed` | `Rainfall` | `PBL_Height` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | $9.15$ | $77.65$ | `2024-01-01 13:30:00+05:30` | $29.638300$ | $63.666743$ | $2.601581$ | $0.000437$ | $1237.756836$ |
| **1** | $9.15$ | $77.65$ | `2024-01-02 13:30:00+05:30` | $30.278406$ | $63.076617$ | $3.570700$ | $0.069962$ | $1043.550415$ |
| **2** | $9.15$ | $77.65$ | `2024-01-03 13:30:00+05:30` | $30.733698$ | $62.373197$ | $2.795616$ | $0.022608$ | $874.722534$ |
| **3** | $9.15$ | $77.65$ | `2024-01-04 13:30:00+05:30` | $30.848566$ | $61.273897$ | $2.988736$ | $0.060230$ | $845.804932$ |
| **4** | $9.15$ | $77.65$ | `2024-01-05 13:30:00+05:30` | $31.191858$ | $61.067186$ | $2.159145$ | $0.109923$ | $947.765625$ |

#### 4.3 Date Range and Temporal Regularity

* **Earliest Timestamp:** `2024-01-01 13:30:00+05:30` (January 1, 2024, 08:00:00 UTC)
* **Latest Timestamp:** `2026-08-16 13:30:00+05:30` (August 16, 2026, 08:00:00 UTC)
* **Total Days:** Exactly $936$ consecutive days ($2024$: 366 days [leap], $2025$: 365 days, $2026$: 205 days).
* **Diurnal Uniformity:** Every single row ($24,336,936$ rows) is recorded at exactly `13:30:00 IST` (`08:00:00 UTC`).
* **Completeness:** Exactly $26,001 \text{ spatial points} \times 936 \text{ days} = 24,336,936 \text{ rows}$. There are zero missing grid days or duplicate timestamps.

#### 4.4 Summary Statistics and Physical Validity

| Parameter | Unit | Min | Max | Mean | Physical Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Temperature` | $^\circ\text{C}$ | $-33.35$ | $47.95$ | $29.53$ | Highly realistic: sub-zero lows in Ladakh/Kashmir winter; highs near $48^\circ\text{C}$ in Rajasthan/Vidarbha pre-monsoon heatwaves |
| `Relative_Humidity` | $\%$ | $2.02$ | $100.00$ | $51.35$ | Within physical bounds $[0, 100]\%$ |
| `Wind_Speed` | $\text{m/s}$ | $0.0008$ | $17.60$ | $2.66$ | High values correspond to coastal and cyclone events |
| `Rainfall` | $\text{mm}$ | $0.00$ | $44.41$ | $0.20$ | Non-negative, consistent with reanalysis precipitation flux |
| `PBL_Height` | $\text{meters}$ | $8.68$ | $5,260.73$ | $1,426.06$ | Crucial physical predictor for AQI: low PBL heights in winter trap pollutants |

#### 4.5 Station IDs, Coordinates, and Timestamps

* **Station IDs:** **None**.
* **Coordinates:** Explicitly present as `latitude` and `longitude` (`DOUBLE`).
* **Timestamps:** Explicitly present as `timestamp_utc` (`TIMESTAMP_TZ`).

---

## Duplicate File Verification

The directory contains an auxiliary file:
`Meteorological_2024_2026_Long (1788502451815).parquet`

* **File Size:** $386,594,973$ bytes (identical to `Meteorological_2024_2026_Long.parquet`)
* **SHA-256 Checksum:** `0df91cb487ac8dd0fb6362c3e8dfd19cacfb866e66f565bdcdb706641f11b87c` (both files)
* **Audit Determination:** This file is a $100\%$ byte-for-byte replica originating from Google Drive file recovery / sync conflict (referenced in `lost_and_found_data.txt`). It does not represent an independent fifth dataset and should be ignored during data processing to prevent double-counting.

---

## Cross-Dataset Joinability Analysis

A critical objective of this audit was verifying whether these independently generated Parquet datasets can be joined into a unified feature store using common geographic and temporal keys.

```mermaid
erDiagram
    GEO_FEATURES_ML ||--o{ METEOROLOGICAL : "1 : 936 (Spatial Key)"
    GEO_FEATURES_ML ||--o{ AOD_DATA : "1 : N (Spatial Key)"
    METEOROLOGICAL ||--o{ AOD_DATA : "1 : {0,1,2} (Spatial + Date Key)"

    GEO_FEATURES_ML {
        double latitude PK
        double longitude PK
        int64 elevation_m
        double NDVI
        int64 LULC_class
        double population_density_2025
    }

    METEOROLOGICAL {
        double latitude PK,FK
        double longitude PK,FK
        date date_key PK
        timestamp timestamp_utc "13:30:00 IST"
        double Temperature
        double Relative_Humidity
        double Wind_Speed
        double Rainfall
        double PBL_Height
    }

    AOD_DATA {
        double latitude PK,FK
        double longitude PK,FK
        date date_key PK
        timestamp timestamp_utc "~13:15 / ~13:45 IST"
        float AOD
        string source_file
        int64 year
    }
```

### 1. Geographic Key Alignment: Exact Match ($100\%$)

We computed the symmetric set difference of distinct `(latitude, longitude)` pairs across all datasets:
$$\Delta(\text{Geo\_Full}, \text{Geo\_ML}) = 0$$
$$\Delta(\text{Geo\_Full}, \text{Meteo}) = 0$$
$$\Delta(\text{Geo\_Full}, \text{AOD}) = 0$$

* **Result:** Every single one of the $26,001$ coordinate points exists in **all four datasets**.
* **Joining Rule:** A direct equi-join on `latitude` and `longitude` (`ON A.latitude = B.latitude AND A.longitude = B.longitude`) executes with zero key mismatches and zero orphaned rows.

### 2. Temporal Key Alignment: Synchronization via Date Key

* **Static Features (`Geographical_Features_India_2025_ML`):** Broadcasts directly across all time periods for each coordinate pair (1-to-many join).
* **Meteorological Dataset:** Fixed at $1$ observation per day per grid cell at `13:30:00+05:30`.
* **AOD Dataset:** Contains up to $2$ observations per day per grid cell at `~13:15:30+05:30` (Slot 1) and `~13:45:30+05:30` (Slot 2).
* **Synchronization Interval:** The meteorological measurement (`13:30 IST`) sits symmetrically within $\pm 15$ minutes of both AOD passes.
* **Recommended Join Strategies:**
  1. **Daily Composite Level (Recommended for Daily AQI Prediction):**
     * Aggregate AOD to daily mean:
       $$\overline{\text{AOD}}_{i, d} = \frac{1}{K}\sum_{k=1}^K \text{AOD}_{i, d, k} \quad (K \in \{1, 2\})$$
     * Join on `latitude`, `longitude`, and `CAST(timestamp_utc AS DATE)`.
     * Produces a clean table with up to $11,246,798$ complete feature vectors across India.
  2. **Overpass Level (For Granular Remote Sensing):**
     * Join the day's meteorological vector (`13:30 IST`) directly to each AOD overpass record matching `CAST(timestamp_utc AS DATE)`.
     * Yields $19,965,209$ complete observation records.

---

## Ground Monitoring Stations Gap Analysis

* **Finding:** None of the existing Parquet datasets contain ground-level air quality observations (e.g., CPCB CAAQMS $\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, or regulatory $\text{AQI}$ values) or monitoring station identifiers.
* **Target Variable Requirement:** To train an AQI or particulate matter predictive model, ground station monitoring data must be obtained or linked.
* **Integration Roadmap:**
  * When CPCB / CAAQMS station records are acquired, each station's fixed coordinate $(lat_s, lon_s)$ can be linked to the nearest grid cell $(lat_g, lon_g)$ using Haversine nearest-neighbor lookup:
    $$\text{GridCell}(s) = \arg\min_{g \in G} \text{Haversine}(lat_s, lon_s, lat_g, lon_g)$$
  * With an average grid resolution of $\sim 10\text{ km}$, maximum distance from any inland point to the nearest grid cell center is $< 7\text{ km}$.

---

## Comprehensive Summary Matrix

| Metric / Dimension | `AOD_India_2024_2026` | `Geographical_Features_India_2025_Full` | `Geographical_Features_India_2025_ML` | `Meteorological_2024_2026_Long` |
| :--- | :--- | :--- | :--- | :--- |
| **Parquet Size** | $70.53\text{ MB}$ | $412.05\text{ KB}$ | $348.23\text{ KB}$ | $386.59\text{ MB}$ |
| **Row Count** | $19,965,209$ | $26,001$ | $26,001$ | $24,336,936$ |
| **Column Count** | $7$ | $9$ | $6$ | $8$ |
| **Temporal Frequency** | Diurnal (~2 passes/day) | Static (Base 2025) | Static (Base 2025) | Daily regular (13:30 IST) |
| **Start Date** | `2024-01-01 13:15:32` | N/A (Static) | N/A (Static) | `2024-01-01 13:30:00` |
| **End Date** | `2026-08-16 13:45:30` | N/A (Static) | N/A (Static) | `2026-08-16 13:30:00` |
| **Missing Values** | $0$ explicit nulls | $0$ explicit nulls | $0$ explicit nulls | $0$ explicit nulls |
| **Latitude Range** | $[6.85^\circ, 35.05^\circ\text{N}]$ | $[6.85^\circ, 35.05^\circ\text{N}]$ | $[6.85^\circ, 35.05^\circ\text{N}]$ | $[6.85^\circ, 35.05^\circ\text{N}]$ |
| **Longitude Range**| $[68.25^\circ, 97.25^\circ\text{E}]$| $[68.25^\circ, 97.25^\circ\text{E}]$| $[68.25^\circ, 97.25^\circ\text{E}]$| $[68.25^\circ, 97.25^\circ\text{E}]$|
| **Distinct Coords** | $26,001$ | $26,001$ | $26,001$ | $26,001$ |
| **Station IDs** | None | None | None | None |
| **Timestamps** | Yes (`timestamp_utc`) | None | None | Yes (`timestamp_utc`) |
| **Join Compatibility**| Full on `(lat, lon, date)` | Full on `(lat, lon)` | Full on `(lat, lon)` | Full on `(lat, lon, date)` |

---

## Action Items & Next Steps

1. **Keep Raw Parquet Files Untouched:** Adhere to read-only raw data immutability.
2. **Handle Duplicate Parquet Safely:** When designing automated ETL pipelines (`src/data/`), point directly to `Meteorological_2024_2026_Long.parquet` and exclude the `(1788502451815)` conflict file.
3. **Data Ingestion Pipeline:** Utilize `DuckDB` or `Polars` for out-of-core joining to keep peak RAM usage low while merging the ~20M row and ~24M row Parquet files.
4. **Acquire / Link Ground Truth AQI:** Prepare the CPCB monitoring station ingestion module to provide target labels ($y$) before initiating model training.
