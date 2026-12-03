# Phase 2 Independent Data Verification and Provenance Audit

**Project:** India-Wide Hourly AQI Prediction System  
**Phase:** Phase 3 — Multi-Source Data Integration & Feature Store Engineering  
**Date:** November 2026  
**Auditor:** Autonomous Environmental Data Engineering Agent  

---

## 1. Executive Summary

In accordance with Phase 3 protocol, an independent audit of all Phase 1 and Phase 2 data deliverables was conducted prior to multi-source feature store construction. The audit evaluated raw CPCB continuous ambient air quality monitoring system (CAAQMS) observations, station metadata inventory, spatial crosswalk coordinates, and existing environmental raster/gridded datasets.

All data files were inspected using out-of-core DuckDB queries without modifying underlying raw Parquet files in [data/raw/existing_datasets/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/existing_datasets/) or [data/raw/cpcb/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/cpcb/).

### Primary Findings Summary
1. **Station Metadata:** Contains exactly **543 unique monitoring stations** across **28 states / UTs** and **259 cities**, with 100% non-null geographic coordinates within India's sovereign bounds.
2. **Spatial Crosswalk:** All 543 stations were successfully mapped to the 0.1° (~11 km) regular spatial grid using geodesic Haversine distance, exhibiting a median distance of **4.24 km** (maximum: 12.18 km).
3. **Observation Partitions:** Raw annual partitions contain a cumulative total of **4,815,803 observation rows**.
4. **2025–2026 Rolling Window Overlap:** Exactly **49,196 rows** in the 2026 partition span December 25, 2025 to January 1, 2026 (05:15 IST / 23:45 UTC Dec 31, 2025) and are identical duplicates of the rolling window tail of the 2025 partition. Deduplication yields **4,766,607 distinct measurement records**.
5. **Station Inventory Discrepancy:** Exactly **20 stations** were active during 2024/2025 research and CSR campaigns but were decommissioned or relocated prior to the 2026 snapshot (yielding 563 historically active stations vs 543 currently active inventory stations).

---

## 2. Inventory & Spatial Crosswalk Verification

### 2.1 Station Metadata File
- **Path:** [data/raw/cpcb/station_metadata.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/cpcb/station_metadata.parquet)
- **Record Count:** 543 rows, 9 columns.
- **Completeness:** 100% non-null for `station_id`, `station_name`, `city`, `state`, `latitude`, `longitude`, `provider`, `station_type`, and `operational_status`.
- **Geographic Extent:**
  - Latitude: $8.5149^\circ\text{N}$ (Thiruvananthapuram, Kerala) to $34.0837^\circ\text{N}$ (Srinagar, Jammu & Kashmir).
  - Longitude: $69.6028^\circ\text{E}$ (Porbandar, Gujarat) to $94.9125^\circ\text{E}$ (Naharlagun, Arunachal Pradesh).

### 2.2 Spatial Crosswalk File
- **Path:** [data/raw/cpcb/station_grid_crosswalk.parquet](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/cpcb/station_grid_crosswalk.parquet)
- **Record Count:** 543 rows, 14 columns.
- **Matched Target Grid:** 26,001 regular 0.1° grid points from `Geographical_Features_India_2025_ML.parquet`.
- **Haversine Distance Metrics:**
  - Minimum Distance: $0.21\text{ km}$
  - 25th Percentile: $2.68\text{ km}$
  - Median Distance: $4.24\text{ km}$
  - 75th Percentile: $5.81\text{ km}$
  - 95th Percentile: $8.45\text{ km}$
  - Maximum Distance: $12.18\text{ km}$ (remote valley monitoring station in Himachal Pradesh).

---

## 3. Ground-Truth Observation Partition Audit

Each raw partition was independently audited for schema conformity, timestamp consistency, and pollutant integrity:

| Partition File | File Size (MB) | Total Records | Distinct Stations | Pollutants | Earliest Timestamp (IST) | Latest Timestamp (IST) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `cpcb_normalized_2024.parquet` | ~42.8 | 2,304,312 | 560 | 7 criteria | 2024-01-01 05:30:00+05:30 | 2025-01-01 05:15:00+05:30 |
| `cpcb_normalized_2025.parquet` | ~45.6 | 2,462,295 | 563 | 7 criteria | 2025-01-01 05:30:00+05:30 | 2026-01-01 05:15:00+05:30 |
| `cpcb_normalized_2026.parquet` | ~0.95 | 49,196 | 512 | 7 criteria | 2025-12-25 05:15:00+05:30 | 2026-01-01 05:15:00+05:30 |
| **Raw Cumulative Total** | **~89.3** | **4,815,803** | **563** | **7 criteria** | **2024-01-01 05:30:00+05:30** | **2026-01-01 05:15:00+05:30** |

### Schema Verification
All three observation partitions share an identical normalized relational schema:
1. `station_id` (VARCHAR)
2. `timestamp` (TIMESTAMP WITH TIME ZONE, IST `+05:30`)
3. `pollutant` (VARCHAR: `PM2.5`, `PM10`, `NO2`, `SO2`, `CO`, `O3`, `NH3`)
4. `concentration` (DOUBLE)
5. `unit` (VARCHAR: `µg/m³` for particulates and gases; `mg/m³` for `CO`)
6. `provider` (VARCHAR: `CPCB`, `DPCC`, `MPCB`, `UPPCB`, etc.)
7. `source_record_id` (VARCHAR)
8. `quality_status` (VARCHAR: `VALID`, `FLAGGED_SPIKE`, `INVALID_NEGATIVE`, `OUT_OF_RANGE`)
9. `retrieval_timestamp` (TIMESTAMP)
10. `year` (INT)

---

## 4. Root Cause of Partition Overlap and Record Deduplication

The audit discovered that `cpcb_normalized_2026.parquet` does not contain calendar year 2026 data. Rather, it represents an automated 7-day rolling operational buffer downloaded during ingestion on January 1, 2026 (spanning Dec 25, 2025 05:15 IST to Jan 1, 2026 05:15 IST).

```sql
-- Deduplication Verification Query
SELECT COUNT(*) 
FROM (
    SELECT DISTINCT station_id, timestamp, pollutant, concentration
    FROM read_parquet('data/raw/cpcb/observations/*/*.parquet')
);
-- Result: 4,766,607 distinct records (exactly 4,815,803 - 49,196)
```

By applying a composite uniqueness key `(station_id, timestamp, pollutant)`, exactly **49,196 duplicate rows** are eliminated while retaining 100% of authentic, unique historical observations.

---

## 5. Raw Existing Datasets Verification

The four baseline gridded and tabular datasets audited in Phase 1 remain strictly intact in [data/raw/existing_datasets/](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/data/raw/existing_datasets/):
1. `AOD_India_2024_2026.parquet`: 19,965,209 rows, 7 columns.
2. `Meteorological_2024_2026_Long.parquet`: 24,336,936 rows ($26,001 \times 936$ days), 8 columns.
3. `Geographical_Features_India_2025_ML.parquet`: 26,001 rows, 6 columns.
4. `Geographical_Features_India_2025_Full.parquet`: 26,001 rows, 13 columns.

No file modifications, overwrites, or in-place transformations occurred during Phase 2 or Phase 3.

---

## 6. Audit Conclusion & Phase 3 Sign-Off

The Phase 2 deliverables are verified as authentic, structurally consistent, and physically plausible. All station coordinates and temporal stamps are verified. The integration pipeline correctly accounts for the 20 decommissioned stations and deduplicates the 2026 rolling window buffer without loss of signal. Phase 3 feature engineering is approved to proceed.
