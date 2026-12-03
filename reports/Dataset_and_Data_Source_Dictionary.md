# Dataset and Data Source Dictionary

**Project:** VayuDrishti – India-Wide Hourly AQI Prediction & HCHO Hotspot Intelligence Platform  
**Document:** `reports/Dataset_and_Data_Source_Dictionary.md`  
**Date:** November 2026  
**Audience:** B.Tech Students, Faculty Evaluators, and Machine Learning Researchers  

---

## 1. Overview and Data Catalog Summary

The VayuDrishti platform integrates in-situ ground observations, satellite remote-sensing retrievals, global meteorological reanalyses, and geospatial terrain models. These data streams feed into two analytical pipelines:
1. **The AQI Prediction Pipeline:** Ground-truth CAAQMS monitoring, hourly autoregressive lags, ERA5 meteorology, and MODIS Aerosol Optical Depth (AOD) driving machine learning forecasts across 13 stations and 26,001 spatial grids.
2. **The HCHO Hotspot Intelligence Pipeline:** Tropospheric Formaldehyde column observations from the Sentinel-5P TROPOMI sensor, Fire Radiative Power (FRP) from satellite thermal observations, and backward atmospheric advection trajectories.

---

## 2. Comprehensive Master Dataset Table

| Dataset Identifier | Primary Source / Organization | Key Variables | Spatial Coverage / Resolution | Temporal Span & Resolution | Processing Level | Primary Purpose in System |
|---|---|---|---|---|---|---|
| **CPCB CAAQMS In-Situ Observations** | Central Pollution Control Board (CPCB), India | PM2.5, PM10, NO2, SO2, CO, O3, NH3 | 13 Benchmark Stations across 8 States/UTs | 2024–2026; Hourly intervals (204,843 station-hours) | Level 2 In-Situ (Normalized & Range Screened) | Supervised target ground truth for ML model training and evaluation |
| **ERA5 Meteorological Reanalysis** | ECMWF / Copernicus Climate Change Service | Temperature (2m), Relative Humidity, Wind Speed (10m), Rainfall, PBL Height, Ventilation Index | Pan-India; 0.1° × 0.1° (~11.1 km) | 2024–2026; Hourly & Daily | Level 4 Reanalysis | Atmospheric dispersion and boundary-layer capping features |
| **MODIS Aerosol Optical Depth (AOD)** | NASA Terra/Aqua MODIS (MCD19A2 MAIAC) | AOD at 550 nm, scan count, QA availability flag | Pan-India; 1 km gridded to 0.1° × 0.1° | 2024–2026; Daily | Level 3 Gridded Product | Columnar particulate loading proxy |
| **SRTM & WorldPop Geospatial Models** | NASA SRTM & WorldPop Consortium | Elevation (m), NDVI (vegetation), LULC class, Population Density 2025 | Pan-India; 26,001 grid cells (0.1° × 0.1°) | Static / Annual 2025 ML projection | Topographic & Demographic Grids | Spatial terrain, surface roughness, and human emission proxy |
| **CPCB Official AQI Sub-Indices** | CPCB NAAQS 2014 Protocol | Sub-Index PM2.5, Sub-Index PM10, Composite AQI, Category | 13 CAAQMS stations & 26,001 grid cells | Aligned to hourly & seasonal dates | Derived Regulatory Standard | Official regulatory health grading and alert categorization |
| **TROPOMI Sentinel-5P Formaldehyde** | ESA / Copernicus Data Space Ecosystem (CDSE) | `tropospheric_HCHO_column_number_density` (mol/m², μmol/m², 10¹⁵ molec/cm²), `qa_value` | Pan-India; 26,001 grid cells (0.1° × 0.1°) | 2024–2026; 4 Seasonal synoptic surfaces (104,004 records) | Level 2/3 Satellite Product (DOAS retrieval) | Regional volatile organic compound (VOC) precursor hotspot identification |
| **FIRMS Active Fire Radiative Power** | NASA FIRMS (MODIS Collection 6.1 & VIIRS 375m) | Fire Radiative Power (FRP in Megawatts), Fire Confidence, Detection Coordinates | Pan-India agricultural and forest fire belts | Daily time-series (Oct–Nov post-monsoon stubble burning period) | Level 3 Thermal Anomaly | FRP–HCHO lag cross-correlation and pyrogenic combustion attribution |
| **Backward Kinematic Trajectories** | NOAA HYSPLIT / Kinematic Wind Vector Integrator | Hours backward (0..48h), Advection Coordinates (Lat, Lon), Pressure Level | Trajectory corridors across Indo-Gangetic Plain and Western Ghats | 48-hour backward tracking (3h time steps) | Kinematic Lagrangian Trajectory | Tracing upwind precursor air-mass transport corridors |

---

## 3. Detailed Data Source Profiles

### 3.1 CPCB CAAQMS Ground-Truth Network
- **Responsible Agency:** Central Pollution Control Board (CPCB), Ministry of Environment, Forest and Climate Change (MoEFCC), Government of India.
- **Physical Instrumentation:** Continuous Ambient Air Quality Monitoring Stations (CAAQMS) utilizing Beta Attenuation Monitors (BAM) for particulate matter (PM2.5, PM10), Ultraviolet Fluorescence for SO2, Chemiluminescence for NO2, Non-Dispersive Infrared (NDIR) for CO, and UV Photometry for Ozone.
- **Station Network in VayuDrishti (13 Benchmark Nodes):**
  1. `site_1406`: Secretariat, Amaravati, Andhra Pradesh (16.541°N, 80.518°E)
  2. `site_163`: Peenya, Bengaluru, Karnataka (13.027°N, 77.494°E)
  3. `site_166`: Sanegurava Halli, Bengaluru, Karnataka (12.993°N, 77.543°E)
  4. `site_118`: DTU, Delhi (28.750°N, 77.111°E)
  5. `site_124`: R K Puram, Delhi (28.563°N, 77.187°E)
  6. `site_301`: Anand Vihar, Delhi (28.647°N, 77.316°E)
  7. `site_144`: Vasundhara, Ghaziabad, Uttar Pradesh (28.660°N, 77.357°E)
  8. `site_5025`: NISE Gwal Pahari, Gurugram, Haryana (28.423°N, 77.149°E)
  9. `site_294`: Sanathnagar, Hyderabad, Telangana (17.456°N, 78.433°E)
  10. `site_272`: Kendriya Vidyalaya, Lucknow, Uttar Pradesh (26.892°N, 80.948°E)
  11. `site_5103`: Nerul, Navi Mumbai, Maharashtra (19.033°N, 73.017°E)
  12. `site_258`: Toll Gate, Tirumala, Andhra Pradesh (13.670°N, 79.350°E)
  13. `site_273`: Ardhali Bazar, Varanasi, Uttar Pradesh (25.350°N, 82.908°E)
- **Quality Assurance Screening:**
  - PM2.5 physical limit: $0.0 \le \text{PM2.5} \le 1000.0\ \mu\text{g/m}^3$; rate-of-change spikes $> 800\ \mu\text{g/m}^3$ flagged.
  - PM10 physical limit: $0.0 \le \text{PM10} \le 2000.0\ \mu\text{g/m}^3$; rate-of-change spikes $> 1500\ \mu\text{g/m}^3$ flagged.
  - Missing sensor periods are preserved as `NaN` and imputed via median feature statistics in the serving pipeline; missing values are never imputed as zero.

---

### 3.2 European Centre for Medium-Range Weather Forecasts (ERA5 Reanalysis)
- **Responsible Agency:** European Centre for Medium-Range Weather Forecasts (ECMWF) under Copernicus.
- **Variables Utilized:**
  1. `Temperature` ($^\circ\text{C}$): 2-meter ambient dry-bulb temperature.
  2. `Relative_Humidity` ($\%$): Derived from 2-meter temperature and dew point.
  3. `Wind_Speed` ($\text{m/s}$): Computed as $\sqrt{u_{10}^2 + v_{10}^2}$ from 10-meter eastward and northward vector winds.
  4. `Rainfall` ($\text{mm}$): Total surface precipitation; drives wet scavenging of airborne particulates.
  5. `PBL_Height` ($\text{m}$): Planetary Boundary Layer Height, measuring vertical convective mixing depth.
  6. `ventilation_index` ($\text{m}^2/\text{s}$): Defined as $\text{Ventilation Index} = \text{Wind Speed} \times \text{PBL Height}$.
- **Physical Interpretation:** Low ventilation index ($V < 1000\text{ m}^2/\text{s}$) indicates atmospheric stagnation where ground emissions are trapped within a compressed nocturnal inversion layer.

---

### 3.3 Satellite Remote Sensing: MODIS AOD & Sentinel-5P TROPOMI HCHO

#### A. MODIS Aerosol Optical Depth (AOD)
- **Sensor:** Moderate Resolution Imaging Spectroradiometer (MODIS) aboard NASA's Terra and Aqua satellites.
- **Algorithm:** Multi-Angle Implementation of Atmospheric Correction (MAIAC) at 550 nm.
- **Role:** Measures total light extinction due to aerosol scattering and absorption along the atmospheric column. Gridded to the 0.1° base mesh. Cloud-obscured pixels are tracked via `aod_available` binary flags.

#### B. Sentinel-5P TROPOMI Tropospheric Formaldehyde (HCHO)
- **Sensor:** TROPOspheric Monitoring Instrument (TROPOMI) on the ESA Sentinel-5 Precursor satellite.
- **Product Identifier:** `S5P_OFFL_L2__HCHO___` (Offline Level-2 Product) / `COPERNICUS/S5P/OFFL/L3_HCHO`.
- **Retrieval Method:** Differential Optical Absorption Spectroscopy (DOAS) fitting within the UV spectral band ($328.5 - 359.0\text{ nm}$).
- **Quality Assurance Flag:** Filtered strictly by `qa_value >= 0.5`, removing pixels with cloud radiance fraction $> 0.5$, solar zenith angles $> 70^\circ$, snow/ice contamination, or non-convergent DOAS fits.
- **Units:**
  - $\text{mol/m}^2$: Base SI unit of column number density.
  - $\mu\text{mol/m}^2$: Practical micromolar column ($1\ \text{mol/m}^2 = 10^6\ \mu\text{mol/m}^2$).
  - $10^{15}\ \text{molec/cm}^2$: Petamolecules per square centimeter ($1\ \text{mol/m}^2 = 60,221.4\ \times 10^{15}\ \text{molec/cm}^2$).

---

### 3.4 Active Fire Radiative Power (NASA FIRMS)
- **Source:** NASA Fire Information for Resource Management System (FIRMS).
- **Instrument:** MODIS (1 km) and VIIRS (375 m) thermal infrared bands (4 μm and 11 μm).
- **Measurement:** Fire Radiative Power (FRP) in Megawatts (MW), quantifying instantaneous radiant heat energy output from open biomass burning and agricultural crop stubble residue fires.
- **Role:** Used in temporal cross-correlation analysis against downwind HCHO column surges across lag horizons $\tau = 0$ to 7 days.

---

## 4. Geospatial Mesh Specifications

- **Coordinate Reference System (CRS):** World Geodetic System 1984 (WGS 84, EPSG:4326).
- **Spatial Bounds:**
  - Minimum Latitude: $6.85^\circ\text{N}$ (Indira Point / Great Nicobar)
  - Maximum Latitude: $35.05^\circ\text{N}$ (Northern Kashmir)
  - Minimum Longitude: $68.25^\circ\text{E}$ (Western Gujarat)
  - Maximum Longitude: $97.25^\circ\text{E}$ (Eastern Arunachal Pradesh)
- **Cell Dimension:** $0.1^\circ \times 0.1^\circ$ (approximately $11.1\text{ km} \times 11.1\text{ km}$ at the equator).
- **Total Discrete Grid Cells:** Exactly 26,001 contiguous terrestrial cells covering the sovereign land territory of India.

---

## 5. Storage Formats & File Manifest

| File System Path | Format | Record Count | Compression | Primary Consumer Module |
|---|---|---|---|---|
| `data/processed/station_hourly_feature_store.parquet` | Apache Parquet | 204,843 | Snappy | `AQIPredictor`, Station Forecast Tabs |
| `data/processed/spatial_aqi_predictions.parquet` | Apache Parquet | 104,004 | Snappy | `SpatialAQIPredictor`, Deck.gl AQI Map |
| `data/processed/spatial_grid_daily_features.parquet` | Apache Parquet | 3,198,123 | Snappy | Spatial training & feature engineering |
| `experiments/phase7/predictions/spatial_uncertainty_predictions.parquet` | Apache Parquet | 104,004 | Snappy | Spatial Uncertainty Explorer |
| `experiments/phase7/predictions/pm25_uncertainty.parquet` | Apache Parquet | 5,000 | Snappy | Model Explainability, Scatter & Residuals |
| `data/processed/hcho/hcho_seasonal_grid.parquet` | Apache Parquet | 104,004 | Snappy | HCHO Hotspot Intelligence Map |
| `data/processed/hcho/hcho_hotspot_clusters.parquet` | Apache Parquet | 29 | Snappy | HCHO Cluster Registry & Ranking |
| `data/processed/hcho/frp_lag_analysis.parquet` | Apache Parquet | 16 | Snappy | FRP-HCHO Lag Cross-Correlation Chart |
| `data/processed/hcho/hcho_backward_trajectories.parquet` | Apache Parquet | 51 | Snappy | 48h Upwind Backward Trajectory Layer |
| `data/processed/hcho/hcho_metadata.json` | JSON | N/A | Plain Text | Pipeline metadata and audit documentation |

---

## 6. Anti-Leakage & Provenance Guarantees

1. **Chronological Partitioning:** Model training strictly utilizes chronological cutoffs (training on 2024 records, validating on walk-forward slices, testing on late 2025–2026 records). No random cross-validation shuffling was permitted across temporal axes.
2. **Autoregressive Lag Causality:** Target PM2.5 and PM10 values at time $T+1$ are predicted exclusively using historical features up to time $T$. Future values ($T+1, T+2$) are rigorously excluded from the feature matrix.
3. **No Target Leakage in Geospatial Predictions:** The 26,001 spatial grids do not contain local in-situ sensor lags; their predictions are driven purely by environmental reanalysis and satellite proxies.
4. **Independent HCHO Isolation:** HCHO column densities are stored in separate datasets (`data/processed/hcho/`) and are never injected into the AQI prediction feature set.
