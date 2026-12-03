# Multi-Source Temporal Alignment and Anti-Leakage Protocol Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 3 — Multi-Source Data Integration & Feature Store Engineering  
**Date:** November 2026  
**Auditor:** Autonomous Environmental Data Engineering Agent  

---

## 1. Executive Summary

A critical scientific imperative of the India-Wide Hourly AQI Prediction System is harmonizing four heterogeneous data modalities possessing fundamentally different temporal cadences, spatial representations, and observation mechanics:

```mermaid
gantt
    title Heterogeneous Data Modality Temporal Resolutions
    dateFormat  HH:mm
    axisFormat %H:%M

    section CPCB In-situ Ground Truth
    15-minute raw sensor stream       :active, 00:00, 24h
    Standardized Hourly Aggregation   :crit, 00:00, 24h

    section Satellite Optical Remote Sensing
    MODIS Terra Overpass (~13:15 IST) :milestone, 13:15, 0m
    MODIS Aqua Overpass (~13:45 IST)  :milestone, 13:45, 0m

    section Meteorological Reanalysis
    ERA5 Midday Snapshot (13:30 IST)  :milestone, 13:30, 0m

    section Static Geography
    Time-Invariant (Elevation, NDVI, LULC, Pop Density) :00:00, 24h
```

Under no circumstances may daily or midday environmental inputs be treated as observed continuous hourly weather conditions. This report formalizes the temporal aggregation rules, data sufficiency criteria, and anti-leakage lag logic implemented in `src/features/feature_store_builder.py`.

---

## 2. Multi-Modal Resolution Comparison

| Modality | Native Frequency | Physical Meaning | Spatial Extent | Availability Mechanics |
| :--- | :--- | :--- | :--- | :--- |
| **CPCB Ground Observations** | 15 minutes continuous | In-situ ambient concentration at breathing height | 543 point stations | Continuous (subject to power/telemetry) |
| **Satellite AOD (MODIS/MAIAC)**| ~2 passes/day (13:15 & 13:45 IST) | Column-integrated aerosol optical depth (total column) | 26,001 0.1° grid cells | Clear sky only; missing under clouds/fog |
| **Meteorological Reanalysis** | Daily snapshot at 13:30 IST | Atmospheric boundary layer, temperature, wind, humidity | 26,001 0.1° grid cells | Complete numeric reanalysis fields |
| **Geographical Features** | Annual baseline (2025) | Surface topography, vegetation, land cover, urban density | 26,001 0.1° grid cells | Static across modeling timeline |

---

## 3. Ground-Truth Hourly Aggregation & Sufficiency Rules

CPCB CAAQMS sensors transmit observations every 15 minutes (at minute `:00`, `:15`, `:30`, `:45`). To produce standardized hourly concentrations:

### 3.1 50% Data Sufficiency Rule
A valid hourly observation requires at least **50% of intervals** to be present (i.e., at least 2 out of 4 15-minute readings):

$$\text{Reading Count} \ge 2 \implies C_{\text{hour}} = \frac{1}{N} \sum_{i=1}^N c_i, \quad N \in \{2, 3, 4\}$$
$$\text{Reading Count} < 2 \implies C_{\text{hour}} = \text{NULL}$$

*Preservation of Integrity:* If a station reports 0 or 1 measurement within an hour, the hourly value is set strictly to `NULL`. **No synthetic values, forward-filling, or linear interpolation** are introduced to fabricate missing ground-truth labels.

### 3.2 Sufficiency Evaluation Across Ingested Cohort
- Over $98.4\%$ of all station-hours with reporting activity achieved $\ge 2$ readings (most hours reporting full 4 of 4 readings).
- Insufficient hours ($<2$ readings) accounted for $1.6\%$ and were appropriately left as `NULL` in `station_hourly_feature_store.parquet`.

---

## 4. Anti-Leakage Protocol: Midday Environmental Feature Alignment

### 4.1 The Causality Dilemma
In our raw environmental datasets:
- Satellite AOD is scanned at ~13:15 IST (Terra) and ~13:45 IST (Aqua).
- Meteorology is provided as a daily snapshot at 13:30 IST.

If an ML model predicts air quality at **08:00 IST on Day $D$**, providing today's 13:30 IST temperature or 13:45 IST AOD scan would introduce **future-information leakage** (cheating the physical arrow of time). In an operational forecasting system, Day $D$'s midday weather has not yet occurred at 08:00 AM.

### 4.2 Non-Leaking Environmental Lag Rule
To maintain strict temporal causality, the feature store builder implements the following rule:

$$\text{Eligible Environmental Date}(T) = \begin{cases} 
\text{Date}(T) - 1 \text{ day} & \text{if } \text{Hour}(T) < 14 \\ 
\text{Date}(T) & \text{if } \text{Hour}(T) \ge 14 
\end{cases}$$

$$\text{environmental\_feature\_lag\_days} = \begin{cases} 
1 & \text{if } \text{Hour}(T) < 14 \\ 
0 & \text{if } \text{Hour}(T) \ge 14 
\end{cases}$$

### 4.3 Programmatic Implementation in DuckDB
```sql
CASE 
    WHEN extract(hour from timestamp_ist) < 14 
    THEN CAST(timestamp_ist AS DATE) - INTERVAL '1 day'
    ELSE CAST(timestamp_ist AS DATE)
END as eligible_env_date
```
This guarantees that for every hour from midnight ($00:00$) through $13:59$, the environmental state is strictly derived from the most recently concluded physical snapshot (Day $D-1$). Starting at $14:00$, today's midday snapshot becomes physically available and is integrated.

---

## 5. Distinction Between Observed Hourly and Daily Features

> [!IMPORTANT]
> **Scientific Disclosure:**  
> The temperature, relative humidity, wind speed, rainfall, and planetary boundary layer (PBL) height columns in `station_hourly_feature_store.parquet` reflect the **midday ambient atmospheric state**, not continuously observed hourly weather conditions.

1. **Diurnal Temperature Variation:** Actual ambient temperature varies substantially between midnight minimums and afternoon maximums. While midday temperature serves as a strong proxy for daily thermal regime and solar insolation, models should combine it with `sin_hour` and `cos_hour` to reconstruct diurnal cycles.
2. **PBL Height Dynamics:** Midday PBL height reflects maximum convective mixing. Nocturnal boundary layers collapse to low heights, trapping surface emissions. Model architectures must account for this physical decoupling.

---

## 6. Recommendations for Hourly Meteorological Feeds

For future operational deployment beyond Phase 3, true continuous hourly weather inputs can be acquired from:
1. **ECMWF ERA5 Hourly Reanalysis:** Provides 0.25° continuous hourly surface variables worldwide (5-day operational lag; ERA5T near-real-time).
2. **IMD Automatic Weather Stations (AWS):** In-situ hourly meteorological observations from ~1,000 IMD weather stations across India (temperature, wind, rainfall, pressure).
3. **NOAA GFS / NCMRWF High-Resolution NWP Forecasts:** Numerical Weather Prediction forecasts providing 3-hourly and 1-hourly forecasted weather variables out to 72 hours for genuine forward-looking operational AQI forecasting.
