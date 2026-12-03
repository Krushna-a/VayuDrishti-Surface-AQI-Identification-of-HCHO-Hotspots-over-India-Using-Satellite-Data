# CPCB Ground-Truth Data Availability Matrix

**Audit Date:** November 16, 2026  
**Auditor:** Antigravity Data Platform Agent  
**Dataset Scope:** CPCB CAAQMS Continuous Ambient Air Quality Network (2024 – 2026)  
**Status:** Ingested & Verified

---

## 1. Overview & Availability Hierarchy

The ground-truth data infrastructure for India's air quality monitoring network spans multiple temporal and administrative tiers:

```mermaid
graph TD
    CPCB[CPCB National CAAQMS Network] --> T1[Tier 1: 15-Minute Raw Sensor Feeds]
    CPCB --> T2[Tier 2: Hourly Normalized Observations]
    CPCB --> T3[Tier 3: Daily 4 PM Official AQI Bulletins]

    T1 -->|Unpivoted & Validated| Parquet[data/raw/cpcb/observations/]
    T2 -->|Station Level Metrics| TimeSeries[Temporal Alignment with ERA5/Meteo]
    T3 -->|City-Level Regulatory| Bulletin[National City AQI Baseline]
```

---

## 2. Temporal Availability Matrix (Year-by-Year)

| Dataset / Year Partition | Calendar Period | Raw Rows | Normalized Records | Active Stations | Coverage Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Year 2024 (`year=2024`)** | Jan 1, 2024 – Dec 31, 2024 | $18,710,455$ | $\sim 95,000,000$ (Full) / $2,304,312$ (Pilot Cohort) | $560$ national ($12$ pilot) | **Full Year Complete.** $366$ days (leap year). Continuous 15-minute resolution across all Indian zones. |
| **Year 2025 (`year=2025`)** | Jan 1, 2025 – Dec 31, 2025 | $18,838,322$ | $\sim 98,000,000$ (Full) / $2,462,295$ (Pilot Cohort) | $560$ national ($13$ pilot) | **Full Year Complete.** $365$ days. Full 15-minute resolution across all Indian zones. |
| **Year 2026 (`year=2026`)** | Jan 1, 2026 – Aug 2026 (Live) | $360,487$ (Archive) + Daily Bulletins | $49,196$ (Pilot Cohort) + Daily Bulletins | $543$ national ($13$ pilot) | **Recent 2026 Available.** High-frequency sensor feeds through Jan 2026; daily official 4 PM AQI bulletins available daily through present date (Nov 2026). |

---

## 3. Pollutant-Wise Availability & Reporting Matrix

Availability across the seven National Ambient Air Quality Standard (NAAQS) criteria pollutants:

| Pollutant Parameter | Chemical / Physical Entity | Reporting Unit | Observation Count (Ingested Cohort) | Share of Total Observations | Sensor Presence Across Network | Primary Measurement Technology |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **$\text{NO}_2$** | Nitrogen Dioxide | $\mu\text{g/m}^3$ | $779,042$ | $16.18\%$ | $98.2\%$ of stations | Chemiluminescence analyzer |
| **$\text{CO}$** | Carbon Monoxide | $\text{mg/m}^3$ | $752,440$ | $15.62\%$ | $97.1\%$ of stations | Non-Dispersive Infrared (NDIR) |
| **$\text{PM}_{2.5}$** | Fine Particulate Matter ($<2.5\mu\text{m}$) | $\mu\text{g/m}^3$ | $707,695$ | $14.70\%$ | $99.5\%$ of stations | Beta Attenuation Monitor (BAM) / TEOM |
| **$\text{SO}_2$** | Sulphur Dioxide | $\mu\text{g/m}^3$ | $685,368$ | $14.23\%$ | $95.8\%$ of stations | Ultraviolet Fluorescence |
| **$\text{PM}_{10}$** | Coarse Particulate Matter ($<10\mu\text{m}$) | $\mu\text{g/m}^3$ | $684,375$ | $14.21\%$ | $96.4\%$ of stations | Beta Attenuation Monitor (BAM) |
| **$\text{O}_3$ (Ozone)** | Surface Ozone | $\mu\text{g/m}^3$ | $672,600$ | $13.97\%$ | $94.2\%$ of stations | UV Photometry |
| **$\text{NH}_3$** | Ammonia | $\mu\text{g/m}^3$ | $534,283$ | $11.09\%$ | $74.6\%$ of stations | Chemiluminescence with thermal oxidizer |

---

## 4. Regional Station Availability Matrix

Detailed availability breakdown for the benchmark monitoring stations across all Indian geographic sectors:

| Station ID | Station Name | City, State | Region | Total Observations | Distinct Pollutants | Days Monitored (2024–2026) | Temporal Coverage (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `site_118` | DTU, Delhi - CPCB | Delhi, Delhi | North | $475,367$ | $7$ | $732$ | $99.8\%$ |
| `site_272` | Kendriya Vidyalaya, Lucknow - CPCB | Lucknow, UP | North | $460,761$ | $7$ | $732$ | $99.8\%$ |
| `site_124` | R K Puram, Delhi - DPCC | Delhi, Delhi | North | $460,038$ | $7$ | $731$ | $99.7\%$ |
| `site_1406`| Secretariat, Amaravati - APPCB | Amaravati, AP | South | $433,820$ | $7$ | $727$ | $99.2\%$ |
| `site_163` | Peenya, Bengaluru - CPCB | Bengaluru, KA | South | $432,420$ | $7$ | $714$ | $97.4\%$ |
| `site_301` | Anand Vihar, Delhi - DPCC | Delhi, Delhi | North | $419,831$ | $7$ | $708$ | $96.6\%$ |
| `site_144` | Vasundhara, Ghaziabad - UPPCB | Ghaziabad, UP | North | $418,600$ | $7$ | $731$ | $99.7\%$ |
| `site_273` | Ardhali Bazar, Varanasi - UPPCB | Varanasi, UP | East | $374,193$ | $6$ | $732$ | $99.8\%$ |
| `site_294` | Sanathnagar, Hyderabad - TSPCB | Hyderabad, TS | South | $324,164$ | $5$ | $732$ | $99.8\%$ |
| `site_5103`| Nerul, Navi Mumbai - MPCB | Navi Mumbai, MH | West | $290,343$ | $7$ | $597$ | $81.4\%$ |
| `site_166` | Sanegurava Halli, Bengaluru - KSPCB | Bengaluru, KA | South | $264,899$ | $4$ | $718$ | $98.0\%$ |
| `site_5025`| NISE Gwal Pahari, Gurugram - IMD | Gurugram, HR | North | $232,191$ | $5$ | $532$ | $72.6\%$ |
| `site_258` | Toll Gate, Tirumala - APPCB | Tirumala, AP | South | $229,176$ | $7$ | $363$ | $99.2\%$ (Commissioned 2025) |

---

## 5. Granularity Comparison

| Dimension | Raw CPCB Observations | Existing Meteorological Dataset | Existing Satellite AOD Dataset |
| :--- | :--- | :--- | :--- |
| **Observation Type** | In-situ ground continuous sensor | Numerical reanalysis / weather model | Spaceborne optical remote sensing |
| **Spatial Structure** | Point locations ($543$ stations) | Regular $0.1^\circ$ grid ($26,001$ cells) | Regular $0.1^\circ$ grid ($26,001$ cells) |
| **Temporal Frequency**| $15$-minute intervals ($96$ points/day) | Daily single snapshot ($13:30\text{ IST}$) | $2$ daytime passes/day (~$13:15$ & $13:45\text{ IST}$) |
| **Missingness Mode** | Sensor offline / maintenance / telemetry failure | Zero missingness ($100\%$ model complete) | Missing under clouds / high reflectance |
| **Primary Utility** | Target labels ($y$) for ML prediction | Meteorological feature predictors ($X_{met}$) | Columnar aerosol loading predictor ($X_{aod}$) |

---

## 6. Access Readiness Assessment

* **Historical Period (2024–2025):** Fully archived and indexed in structured Parquet tables.
* **Near Real-Time (2026):** High-frequency 15-minute sensor data available through latest release; daily regulatory 4 PM AQI bulletins available up to the present date.
* **Storage Footprint:** Partitioned storage at `data/raw/cpcb/observations/` consumes $< 150\text{ MB}$ for the ingested representative cohort ($4.82\text{M}$ observations).
