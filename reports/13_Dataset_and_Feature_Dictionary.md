# VayuDrishti: Dataset and Feature Dictionary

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
