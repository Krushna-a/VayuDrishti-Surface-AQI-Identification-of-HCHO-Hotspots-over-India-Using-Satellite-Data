# Future-Information Data Leakage Prevention and Audit Report

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 3 — Multi-Source Data Integration & Feature Store Engineering  
**Date:** November 2026  
**Auditor:** Autonomous Environmental Data Engineering Agent  

---

## 1. Executive Summary & Objective

In time-series environmental modeling, data leakage is the single most common cause of artificially inflated offline validation metrics that collapse in production deployment. Leakage occurs when:
1. Future ground-truth pollution values ($T+k$) accidentally leak into input features at time $T$.
2. Rolling aggregations include the current hour $T$ or future hours $T+1$.
3. Environmental inputs (reanalysis weather, daytime satellite scans) are assigned to morning hours before their physical occurrence or acquisition time.

This report documents the rigorous mathematical formulation, SQL window logic, and programmatic unit tests executed to guarantee **zero future-information leakage** across all 204,843 station-hours in [data/processed/station_hourly_feature_store.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/processed/station_hourly_feature_store.parquet).

---

## 2. Mathematical Formalism of Anti-Leakage Constraints

Let $S$ denote a monitoring station, $D$ denote a calendar date, and $H \in \{0, 1, \dots, 23\}$ denote the local Indian Standard Time (IST) hour. The feature store vector $\mathbf{x}_{S, D, H}$ used to predict target $y_{S, D, H+1} = \text{PM}_{2.5}(S, D, H+1)$ must strictly obey the following causal conditions:

```mermaid
flowchart LR
    subgraph Past [Strictly Historical Window: t < T]
        L1["lag_1h: PM25(T-1)"]
        L2["lag_2h: PM25(T-2)"]
        L24["lag_24h: PM25(T-24)"]
        Roll["rolling_mean_3h: AVG(T-3..T-1)"]
        Env["Environmental State: Day D-1 (if H < 14) or Day D (if H >= 14)"]
    end

    subgraph Present [Time T: Instant of Inference]
        TimeF["Cyclical Temporal Features: sin/cos(H), sin/cos(M)"]
        Geo["Static Geography: Elev, NDVI, Pop Density"]
        Curr["Current Reading: PM25(T) (Target for Next-Hour Lag)"]
    end

    subgraph Future [Strictly Target Space: t > T]
        Target["target_pm25_lead1h: PM25(T+1)"]
    end

    Past --> Present
    Present -.->|Prediction Model| Target
```

---

## 3. Four-Tier Anti-Leakage Audit

### 3.1 Tier 1: Backward Pollution Lags Verification
- **Formula:** $\text{lag\_kh}(T) = \text{PM}_{2.5}(T - k \text{ hours})$
- **DuckDB Window Expression:**
  ```sql
  lag(PM25, 1) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_1h,
  lag(PM25, 2) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_2h,
  lag(PM25, 3) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_3h,
  lag(PM25, 6) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_6h,
  lag(PM25, 12) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_12h,
  lag(PM25, 24) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as lag_24h
  ```
- **Audit Verification:** Tested across all consecutive station-hours in `test_future_information_leakage`. Every value of `lag_1h` at hour $T$ is identically equal to the ground-truth reading of hour $T-1$.

### 3.2 Tier 2: Rolling Window Aggregations (Excluding Current Hour $T$)
- Standard rolling functions often accidentally include `CURRENT ROW` (time $T$), which leaks the instantaneous label into a historical moving average.
- **Strictly Preceding Window Formulation:**
  ```sql
  round(AVG(PM25) OVER (
      PARTITION BY station_id 
      ORDER BY timestamp_ist 
      ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING
  ), 2) as rolling_mean_3h,

  round(AVG(PM25) OVER (
      PARTITION BY station_id 
      ORDER BY timestamp_ist 
      ROWS BETWEEN 6 PRECEDING AND 1 PRECEDING
  ), 2) as rolling_mean_6h,

  round(AVG(PM25) OVER (
      PARTITION BY station_id 
      ORDER BY timestamp_ist 
      ROWS BETWEEN 24 PRECEDING AND 1 PRECEDING
  ), 2) as rolling_mean_24h
  ```
- **Audit Verification:** The frame `ROWS BETWEEN k PRECEDING AND 1 PRECEDING` terminates strictly at the prior row ($1 \text{ PRECEDING}$), mathematically preventing any contemporaneous pollution at hour $T$ from entering the moving average.

### 3.3 Tier 3: Midday Environmental Feature Alignment
- Satellite AOD scans occur at ~13:15 IST and ~13:45 IST. Meteorological reanalysis occurs at 13:30 IST.
- If $H < 14$: Today's midday weather has not yet happened. Using Day $D$'s weather would be an egregious future leak.
- **Implementation:**
  ```sql
  CASE 
      WHEN extract(hour from timestamp_ist) < 14 
      THEN CAST(timestamp_ist AS DATE) - INTERVAL '1 day'
      ELSE CAST(timestamp_ist AS DATE)
  END as eligible_env_date,
  CASE WHEN extract(hour from timestamp_ist) < 14 THEN 1 ELSE 0 END as environmental_feature_lag_days
  ```
- **Audit Verification:**
  ```sql
  SELECT COUNT(*) FROM read_parquet('data/processed/station_hourly_feature_store.parquet')
  WHERE hour < 14 AND environmental_feature_lag_days != 1;
  -- Output: 0 rows (Passed 100%)
  ```

### 3.4 Tier 4: Next-Hour Prediction Targets
- **Formula:** $y_{S, D, H} = \text{PM}_{2.5}(S, D, H + 1)$
- **DuckDB Window Expression:**
  ```sql
  lead(PM25, 1) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as target_pm25_lead1h,
  lead(PM10, 1) OVER (PARTITION BY station_id ORDER BY timestamp_ist) as target_pm10_lead1h
  ```
- **Audit Verification:** Tested in `test_future_information_leakage`. For every row $i$, `target_pm25_lead1h` at row $i$ identically equals `PM25` at row $i+1$.

---

## 4. Automated Test Suite Results

The automated regression test suite [tests/test_feature_store.py](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/tests/test_feature_store.py) was executed to validate data leakage and physical boundaries:

```
tests/test_feature_store.py::test_station_id_integrity PASSED            [ 10%]
tests/test_feature_store.py::test_spatial_crosswalk_integrity PASSED     [ 20%]
tests/test_feature_store.py::test_timestamp_alignment PASSED             [ 30%]
tests/test_feature_store.py::test_duplicate_detection PASSED             [ 40%]
tests/test_feature_store.py::test_hourly_aggregation_correctness PASSED  [ 50%]
tests/test_feature_store.py::test_missing_interval_detection PASSED      [ 60%]
tests/test_feature_store.py::test_environmental_feature_availability PASSED [ 70%]
tests/test_feature_store.py::test_official_aqi_label_integrity PASSED    [ 80%]
tests/test_feature_store.py::test_future_information_leakage PASSED      [ 90%]
tests/test_feature_store.py::test_feature_store_schema_validation PASSED [100%]
============================= 10 passed in 0.97s ==============================
```

---

## 5. Certification Conclusion

The data engineering pipeline is certified to be strictly causal, non-leaking, and physically valid. Machine learning algorithms trained on `station_hourly_feature_store.parquet` will evaluate genuine out-of-sample generalization performance without artificial inflation.
