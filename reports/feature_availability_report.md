# Feature Availability and Real-Time Operational Latency Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 3 — Multi-Source Data Integration & Feature Store Engineering  
**Date:** November 2026  
**Auditor:** Autonomous Environmental Data Engineering Agent  

---

## 1. Executive Summary

An air-quality machine learning model trained on historical data often suffers from operational drift or failure when deployed live if the feature engineering pipeline assumes zero-latency data access. In real-world environments, ground-truth sensors experience transmission delays, satellite retrievals require orbital downlink and atmospheric correction, and numerical weather reanalysis models operate on a multi-day delay.

This report evaluates feature availability in two contrasting contexts:
1. **Historical Training Regime:** Retrospective access where all modalities are indexed with ground-truth labels available.
2. **Operational Real-Time Inference Regime:** Forward-looking deployment where inputs arrive with distinct latencies and asynchronous availability.

---

## 2. Ingestion Latency and Availability Timeline

```mermaid
gantt
    title Operational Latency of Predictive Features at Time T
    dateFormat X
    axisFormat %s

    section Real-Time Features
    CPCB In-Situ Stream (Lag 15-45 min)    :crit, 0, 45
    Temporal Encodings (Lag 0 min)          :active, 0, 1
    Static Geography (Lag 0 min)            :active, 0, 1

    section Environmental Feeds
    NWP Weather Forecast (GFS/IMD)          :0, 120
    Satellite L2 AOD Overpass (Lag 6-18h)   :120, 720
    Reanalysis Weather (ERA5, Lag 5 days)   :720, 1440
```

---

## 3. Modality-by-Modality Availability Profile

| Feature Modality | Historical Availability (Training) | Operational Live Latency (Inference) | Recommended Live Data Feed | Fallback Strategy During Sensor Outages |
| :--- | :--- | :--- | :--- | :--- |
| **Ground-Truth Pollution ($y$, Lags)** | 100% available in historical archives | **15 to 45 minutes** transmission lag via CPCB CCR API | Automated CPCB CCR / OpenAQ polling daemon | Use historical lag features ($T-2\text{h}$, $T-3\text{h}$) when $T-1\text{h}$ is delayed; rely on spatial and meteorological priors |
| **Meteorological Inputs ($X_{met}$)** | Fixed daily snapshot at 13:30 IST | Reanalysis (ERA5) has **5-day lag**; unusable for real-time live forecasting | Operational NWP forecasts (NOAA GFS 0.25° or NCMRWF Unified Model) | Use 24-hour forecasted meteorological fields rather than reanalysis |
| **Satellite AOD ($X_{aod}$)** | 1 to 2 scans/day (MODIS MAIAC) | **6 to 24 hours** orbital processing latency for MODIS Level 2 products | Near-Real-Time (NRT) MODIS / VIIRS or geostationary INSAT-3D/3DR AOD | Forward-fill most recent clear-sky AOD observation with decay; flag with `aod_available = 0` |
| **Temporal Features ($X_{time}$)** | Exact from timestamp | **Zero latency** (computable instantly from system clock) | Python datetime arithmetic | Not applicable (deterministic) |
| **Static Geography ($X_{geo}$)** | Fully indexed | **Zero latency** (pre-loaded spatial lookup table) | In-memory spatial index (KD-Tree / DuckDB) | Not applicable (time-invariant) |

---

## 4. Real-Time Deployment Architecture for Phase 4 & Beyond

To execute real-time next-hour AQI forecasts ($T+1\text{h}$) in a live production environment:

### Step 1: Real-Time Ground-Truth Polling
- Ingest the latest CPCB reading for station $S$ at time $T$.
- If time $T$ is available: construct `lag_1h = PM25(T)`, `lag_2h = PM25(T-1)`.
- If time $T$ has not yet landed in the API: use `lag_1h = PM25(T-1)` and adjust lag offsets accordingly, setting `imputation_flag = 1`.

### Step 2: Meteorological Forecast Integration
- Rather than waiting 5 days for ERA5 reanalysis, the production system must query a 24-hour numerical weather prediction (NWP) model (such as Open-Meteo API, NOAA GFS, or IMD WRF).
- This provides forecasted Temperature, Wind Speed, Relative Humidity, and Boundary Layer Height for hour $T$ and $T+1$ with zero lag.

### Step 3: Satellite AOD Processing
- For daytime hours where satellite overpass has occurred and downlink is processed, insert latest valid AOD.
- For cloudy, foggy, or night-time hours, set `aod_available = 0` and pass `AOD = NULL` (or median-imputed with indicator flag). Gradient boosted decision trees (LightGBM/XGBoost) natively handle missing feature values along optimal split paths.

---

## 5. Summary of Engineering Guarantees

1. **Physical Soundness:** The feature store built in Phase 3 strictly enforces that no data source is queried ahead of its physical availability date.
2. **Missingness Indicator Parity:** Features like `aod_available` and `meteo_available` provide the machine learning model with explicit signals regarding feature observability, ensuring models trained on historical data behave reliably during live operational inference.
