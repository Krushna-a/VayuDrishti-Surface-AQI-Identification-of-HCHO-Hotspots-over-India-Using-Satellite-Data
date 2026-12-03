# Final Project Limitations & Scientific Disclosures

**Project:** India-Wide Hourly AQI Prediction System  
**Document:** Scientific Limitations, Data Disclosures & Operational Boundaries  
**Date:** November 2026  
**Auditor / Scientific Lead:** Autonomous Environmental Machine Learning Validation Agent  

---

## 1. Executive Disclosure Statement

To maintain rigorous scientific defense and integrity for academic demonstration, this document delineates the precise operational boundaries, data coverage constraints, and methodological assumptions of the India-Wide Hourly AQI Prediction System.

All machine-learning claims must be interpreted strictly within these documented constraints.

---

## 2. In-Situ Ground Truth Ingestion: 13 Benchmark Stations vs 543 National Inventory

| Entity | Count | Temporal Scope | Description & Role |
| :--- | :---: | :---: | :--- |
| **National CPCB Metadata Inventory** | 543 stations | Static (2024–2026) | National inventory of all recognized CAAQMS stations across 28 states and 8 union territories. |
| **Ingested Hourly Ground-Truth Cohort** | **13 stations** | Continuous 732 Days (2024–2026) | High-fidelity, continuous station-hourly feature store (**204,843 station-hours**) used for all supervised hourly temporal forecasting models. |

### Scientific Implications
1. **No Artificial Data Fabrication**: In accordance with project instructions, unverified or decommissioned historical stations with incomplete sensor feeds were not fabricated. The 13 stations represent authentic continuous multi-pollutant ground truth across North, South, East, and West India (Delhi NCR, Bengaluru, Hyderabad, Lucknow, Varanasi, Navi Mumbai, Amaravati, Tirumala).
2. **Scope of Hourly Temporal Forecasting**: The champion model ($R^2 = 0.908$, $\text{MAE} = 13.40 \ \mu\text{g/m}^3$) is rigorously validated for temporal forecasting at representative urban and semi-urban monitoring stations, but does not claim continuous hourly in-situ monitoring in states lacking CAAQMS ingestion.

---

## 3. Spatial Generalization & Rural Extrapolation Limitations

1. **Distinct Modeling Objectives**:
   - **Hourly Station Forecasting**: Multi-horizon temporal forecasting using sensor lag continuous feedback (`lag_1h` .. `lag_24h`) at monitored stations.
   - **Seasonal India-Wide Spatial Estimation**: Continuous ambient particulate and AQI surface mapping across all **26,001 0.1° × 0.1° grid cells** using satellite AOD and reanalysis meteorology without requiring local sensor lags.
2. **Absence of Independent Geographic Holdout Validation**:
   - The spatial environmental regressors ([models/spatial_pm25_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm25_hgb.joblib) and [models/spatial_pm10_hgb.joblib](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/models/spatial_pm10_hgb.joblib)) were validated on **temporal holdout data (2025 H1)** from the monitored stations ($R^2 = 0.4159$ for PM2.5, $R^2 = 0.6580$ for PM10).
   - Because all CAAQMS monitors are located in urban or semi-urban airsheds, the spatial model has **not been verified against independent in-situ monitors in rural interior regions** (e.g., rural Madhya Pradesh, interior Odisha, or tribal Chhattisgarh). Spatial rural estimates represent satellite/meteorological extrapolations, not ground-truth measurements.

---

## 4. Meteorological and Satellite Remote Sensing Disclosures

1. **Meteorological Resolution (ERA5 Reanalysis)**:
   - Planetary Boundary Layer (PBL) height, surface wind speed, temperature, relative humidity, and the derived Atmospheric Ventilation Index ($V = WS \times PBL$) originate from ERA5 reanalysis fields rather than high-frequency micro-scale anemometers installed directly at sensor inlet heights.
2. **Cloud-Cover Dependency & Monsoon AOD Dropout**:
   - Satellite Columnar Aerosol Optical Depth (AOD) from MODIS/VIIRS requires clear-sky daylight conditions. During the Indian Southwest Monsoon (July–August), persistent deep convective cloud cover creates extensive satellite AOD data gaps (`aod_available = 0`). The system relies on precipitation scavenging physics and meteorological fallbacks during cloudy intervals.

---

## 5. AQI Label Provenance & Data Sufficiency Standards

1. **CPCB Data Sufficiency Rule**:
   - Under official CPCB protocol (2014), an official National Daily AQI Bulletin requires **a minimum of 3 valid pollutants**, at least one of which must be $\text{PM}_{2.5}$ or $\text{PM}_{10}$, with at least 16 hours of valid monitoring per 24-hour cycle.
2. **Two-Pollutant Model AQI Proxy**:
   - Operational model forecasts dynamically predict continuous $\text{PM}_{2.5}$ and $\text{PM}_{10}$. The resulting operational index is a **Two-Pollutant Particulate Sub-Index Proxy** ($\max(I_{\text{PM2.5}}, I_{\text{PM10}})$). While particulate matter governs $>90\%$ of non-attainment episodes in India, it does not evaluate trace gases ($\text{SO}_2, \text{NO}_2, \text{CO}, \text{O}_3, \text{NH}_3$) dynamically.
3. **Internal City Aggregation vs Original 4 PM PDF Bulletins**:
   - In [data/processed/official_aqi_labels.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/official_aqi_labels.parquet), the **6,285 city rows** tagged with `label_type = "OFFICIAL_CITY_BULLETIN_4PM"` were **computed internally** by averaging station-level calculated 24h daily AQIs across monitored stations within each city, following CPCB's city-averaging formula. They were not scraped directly from CPCB's official 4 PM bulletin PDF/bulletin repository.

---

## 6. Forecast Horizon Decay & Lead-Time Decay

| Forecast Horizon | Model Architecture | Test $R^2$ | Test MAE ($\mu\text{g/m}^3$) | Operational Utility |
| :--- | :--- | :---: | :---: | :--- |
| **Next-Hour ($T+1$)** | Champion HGB Regressor | **0.9079** | **13.40** | High-precision immediate early warning. |
| **6-Hour Ahead ($T+6$)** | Multi-Horizon HGB Regressor | **0.5933** | **19.11** | Tactical short-term advisory and school/commute planning. |
| **12 to 24 Hours ($T+12, T+24$)** | Statistical Lags Alone | <0.40 | >30.0 | Rapid decay; requires coupling to numerical weather prediction (NWP). |

Without real-time coupling to operational Numerical Weather Prediction (NWP) dynamical models (e.g., WRF-Chem or NCMRWF), statistical and gradient-boosted models experience natural decay beyond 6 hours due to sudden meteorological shifts (e.g., convective storms or frontal passages).

---

## 7. Dashboard Operating Nature

The interactive web dashboard in [dashboard/app.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/dashboard/app.py) operates on:
1. **Historical Ground-Truth Replay**: Ingests the offline processed feature store (`data/processed/station_hourly_feature_store.parquet`) spanning January 1, 2024 to January 1, 2026.
2. **Interactive What-If Simulation**: Generates on-the-fly model predictions from user-adjusted meteorological sliders.
3. **No Live Socket Streaming**: The dashboard does **not** maintain an active, real-time live network socket or automated polling scraper to the CPCB Central Control Room portal.

---

## 8. Summary Table of Disclosures

| Area | Current System Implementation | Documented Academic Boundary |
| :--- | :--- | :--- |
| **Ground Truth Stations** | 13 CPCB CAAQMS Stations (204,843 station-hours) | Urban/semi-urban benchmark cohort, not 543-station nationwide coverage. |
| **Spatial Validation** | 26,001 grid cells across 4 seasons (104,004 records) | Validated on temporal holdout; unmonitored rural cells lack rural ground-truth sensors. |
| **AQI Formula** | $\max(I_{\text{PM2.5}}, I_{\text{PM10}})$ using CPCB breakpoints | Two-pollutant particulate proxy, not full 7-pollutant official bulletin. |
| **City AQI Labels** | Internal city mean across monitored stations | Calculated city aggregate adhering to CPCB rules, not scraped PDF bulletins. |
| **Operational Dashboard** | Streamlit app replaying historical data + simulator | Offline historical replay and what-if simulation, not a live streaming feed. |
| **Effective Horizon** | 1-hour ($R^2 = 0.908$) to 6-hour ($R^2 = 0.593$) | Accuracy decays beyond 6 hours without NWP coupling. |
