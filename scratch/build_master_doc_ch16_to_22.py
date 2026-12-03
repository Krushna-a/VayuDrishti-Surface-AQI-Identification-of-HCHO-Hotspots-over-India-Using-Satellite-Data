import os

def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

ch16_to_22 = r"""
---

## Chapter 16 – HCHO Hotspot Intelligence

```mermaid
graph TD
    subgraph "Stage 3B.1: HCHO Data Preparation"
        S5P["Sentinel-5P TROPOMI L2/L3 Swath"] --> QA["Quality Filtering (qa_value >= 0.5)"]
        QA --> CANON["Unit Canonicalization (mol/m2, umol/m2, 10^15 molec/cm2)"]
        CANON --> SEAS["Seasonal Stratification (104,004 records across 26,001 cells)"]
    end

    subgraph "Stage 3B.2: Z-Score Anomaly Detection"
        SEAS --> ZCALC["Seasonal Spatial Z-Score: Z = (C - mu_s) / sigma_s"]
        ZCALC --> ZFILT["Anomaly Filtering: Z >= 2.0 (4,009 Anomalous Pixels)"]
    end

    subgraph "Stage 3B.3: DBSCAN Spatial Clustering"
        ZFILT --> RAD["Spherical Radians Conversion"]
        RAD --> DBS["DBSCAN (eps=65 km, MinPts=6, metric=Haversine)"]
        DBS --> CLUST["29 Regional Hotspot Clusters Identified"]
    end

    subgraph "Stage 3B.4: Potential Source Analysis"
        CLUST --> FRP["NASA FIRMS FRP Lag Correlation (tau in [-3, +3 days])"]
        CLUST --> TRAJ["Kinematic Backward Advection Trajectories (48h Upwind)"]
        FRP --> EVAL["Source Categorization: Pyrogenic vs Biogenic vs Industrial"]
        TRAJ --> EVAL
    end
```

*Figure 16.1: Complete End-to-End Satellite HCHO Hotspot Intelligence and Source Attribution Pipeline.*

---

### Stage 3B.1: HCHO Data Preparation

```mermaid
graph LR
    L2["TROPOMI L2 DOAS Swath (328.5 - 359 nm)"] --> QA["Filter: qa_value >= 0.5 (Cloud fraction < 0.5, SZA < 70 deg)"]
    QA --> REGRID["Spatial Binning: 0.1 deg Regular Grid (26,001 Cells)"]
    REGRID --> CONV["Unit Conversion: mol/m2 -> umol/m2 & 10^15 molec/cm2"]
    CONV --> GRID["data/processed/hcho/hcho_seasonal_grid.parquet"]
```

*Figure 16.2: Stage 3B.1 HCHO Data Preparation Pipeline.*

- **Product Specifications:** S5P_OFFL_L2__HCHO___ / COPERNICUS/S5P/OFFL/L3_HCHO, processor `v2.04.01`.
- **Spectrometric Fitting:** DOAS fitting window $328.5 - 359.0\text{ nm}$.
- **Quality Filter:** Pixels retained strictly when $\text{qa\_value} \ge 0.5$.
- **Unit Factor:** $1\ \text{mol/m}^2 = 60,221.4076 \times 10^{15}\ \text{molec/cm}^2$.
- **Seasonal Corpus:** Exactly **104,004 records** across 26,001 grid cells $\times$ 4 seasons.

---

### Stage 3B.2: Z-Score Anomaly Detection

```mermaid
graph TD
    IN["Seasonal HCHO Grid (104,004 Rows)"] --> STAT["Compute Seasonal Continental Baselines: Mean mu_s and Std sigma_s"]
    STAT --> ZS["Calculate Standardized Anomaly: Z_i,s = (C_i,s - mu_s) / sigma_s"]
    ZS --> THRESH{"Is Z_i,s >= 2.0?"}
    THRESH -- Yes --> ANOM["Classify as Anomalous Pixel (4,009 Pixels Nationwide)"]
    THRESH -- No --> BASE["Classify as Normal Seasonal Background"]
```

*Figure 16.3: Stage 3B.2 Z-Score Anomaly Detection Logic.*

By stratifying Z-scores by season, the engine eliminates false positives caused by natural seasonal temperature swings:
$$Z_{i,s} = \frac{C_{i,s} - \mu_s}{\sigma_s}$$
- Total anomalous pixels nationwide ($Z \ge 2.0$): **4,009 pixels**.

---

### Stage 3B.3: DBSCAN Clustering

```mermaid
graph TD
    AP["4,009 Anomalous Pixels"] --> CONV["Convert (Lat, Lon) to Spherical Radians"]
    CONV --> DBS["DBSCAN Algorithm<br>Metric: Haversine<br>Eps: 65.0 km / 6371 km = 0.0102 rad<br>MinPts: 6 Pixels (~740 sq km)"]
    DBS --> OUT["Cluster Label Assignment"]
    OUT --> NOISE["Noise Pixels (Cluster ID = -1)"]
    OUT --> CORE["29 Regional Hotspot Clusters (Cluster IDs 0 to 28)"]
```

*Figure 16.4: Stage 3B.3 DBSCAN Spherical Hotspot Clustering Workflow.*

- **Epsilon Rationale ($\epsilon = 65\text{ km}$):** Corresponds to the physical 3- to 6-hour atmospheric advection scale of reactive VOC plumes under typical wind speeds ($3 - 5\text{ m/s}$).
- **Core Density ($\text{MinPts} = 6$):** Enforces a minimum spatial footprint of ~$740\text{ km}^2$, discarding isolated flaring noise.
- **Output:** Exactly **29 persistent regional clusters** (`data/processed/hcho/hcho_hotspot_clusters.parquet`).

---

### Stage 3B.4: Potential Source Analysis

```mermaid
graph LR
    subgraph "FRP Cross-Lag Analysis"
        F1["NASA FIRMS Daily FRP (MW)"] --> XCORR["Cross-Lag Pearson r(tau) for tau in [-3, +3 days]"]
        H1["TROPOMI Daily HCHO Column"] --> XCORR
        XCORR --> RES1["Punjab Agricultural Belt: Peak r = 0.9792 at tau = +1 day (p < 1e-41)"]
    end

    subgraph "Kinematic Backward Advection"
        W1["ERA5 Horizontal Wind Vectors (u, v)"] --> INT["Lagrangian Backward Integration (Delta t = 3600 s)"]
        POS["Receptor Site: Delhi NCR (28.65 N, 77.22 E)"] --> INT
        INT --> TRAJ["48-Hour Advection Trajectory (51 Waypoints)"]
        TRAJ --> RES2["Advection Footprint Traces Directly to Punjab Stubble Fires"]
    end
```

*Figure 16.5: Stage 3B.4 FRP Lag-Correlation and Backward Advection Trajectory Analysis.*

#### 1. Fire Radiative Power (FRP) Lag Correlation
Cross-lagged Pearson correlation series between daily NASA FIRMS FRP and satellite $\text{HCHO}$:
$$r(\tau) = \frac{\sum (FRP_t - \bar{FRP})(HCHO_{t+\tau} - \bar{HCHO})}{\sigma_{FRP} \sigma_{HCHO}}$$
- **Punjab Agricultural Belt:** Peak correlation occurs at **$\tau = +1\text{ day}$** ($r = 0.9792, p < 10^{-41}$), proving that crop stubble fires on day $t$ maximize downwind formaldehyde columns on day $t+1$ due to overnight secondary photochemical oxidation.
- **Western Ghats Control:** Near-zero correlation ($r < 0.15, p > 0.35$), confirming uncoupled biogenic isoprene emission.

#### 2. Kinematic Backward Trajectories
Integrating ERA5 horizontal wind vectors backward over 48 hours ($\Delta t = 3600\text{ s}$):
$$x_{t - \Delta t} = x_t - u(x_t, y_t, t) \cdot \Delta t, \quad y_{t - \Delta t} = y_t - v(x_t, y_t, t) \cdot \Delta t$$
Traced backward from Delhi NCR, trajectories pass directly over high-fire clusters in Sangrur and Patiala, confirming transboundary advection.

---

## Chapter 17 – HCHO and AQI: Relationship and Differences

To maintain scientific credibility, VayuDrishti maintains strict conceptual separation between ground AQI and satellite $\text{HCHO}$:

| Comparative Dimension | Air Quality Index (AQI) Engine | HCHO Hotspot Intelligence Engine |
| :--- | :--- | :--- |
| **Physical Domain** | Ground-level ambient air ($0 - 10\text{ m}$ breathing zone) | Vertically integrated tropospheric column ($0 - 12\text{ km}$) |
| **Target Quantity** | Criteria particulate mass ($\text{PM}_{2.5}, \text{PM}_{10}$ in $\mu\text{g/m}^3$) | Columnar trace gas density ($\text{mol/m}^2, \mu\text{mol/m}^2$) |
| **Observation Platform** | Physical in-situ ground CAAQMS stations | Spaceborne ultraviolet spectrometer (TROPOMI) |
| **Chemical Nature** | End-product aerosols (physical particles) | Short-lived reactive chemical precursor ($1.5 - 4\text{h}$ lifetime) |
| **Operational Role** | Direct human health risk warning | Upstream emission tracking & secondary smog catalyst detection |
| **Temporal Granularity** | Hourly predictive forecasting ($t+1\text{h}$ and $t+6\text{h}$) | Seasonal and daily overpass mapping (~13:30 IST) |
| **Spatial Infilling** | Supervised regression mapping across 26,001 grid cells | Spatial Z-score anomaly detection & DBSCAN clustering |

---

## Chapter 18 – Dashboard and Application

```mermaid
graph TD
    APP["dashboard/app.py (Streamlit Web Platform)"] --> M1["Module 1: National Overview & Real-Time Gauges"]
    APP --> M2["Module 2: India-Wide Spatial AQI Heatmap (26,001 Cells)"]
    APP --> M3["Module 3: Multi-Horizon Station Forecasting (1h & 6h)"]
    APP --> M4["Module 4: CPCB Station Network Health Diagnostic"]
    APP --> M5["Module 5: Atmospheric What-If Policy Simulator"]
    APP --> M6["Module 6: Spatial Uncertainty & Disagreement Explorer"]
    APP --> M7["Module 7: Comparative Model Performance Benchmarks"]
    APP --> M8["Module 8: Satellite HCHO Hotspot & Source Intelligence"]

    CACHE["High-Performance Caching Layer"] --> APP
    CACHE --> R_CACHE["@st.cache_resource: Pre-loaded Models & Predictors"]
    CACHE --> D_CACHE["@st.cache_data: In-Memory Parquet Arrow Tables"]
```

*Figure 18.1: Integrated Dashboard Modular Architecture and Caching Structure.*

---

## Chapter 19 – Software and Technology Stack

- **Python Runtime:** Python 3.13.3.
- **Machine Learning & Spatial Algorithms:** Scikit-Learn (1.6.1), XGBoost (3.1.1), SciPy (KD-Tree, Haversine, Pearson).
- **Columnar Data Storage & OLAP Engine:** Apache Parquet, DuckDB (1.2.0), PyArrow (19.0.0).
- **Web Platform & Geospatial Visualization:** Streamlit (1.42+), PyDeck (0.9.1 / Deck.gl), Plotly (6.0.0).
- **Quality Assurance & Verification:** Pytest (9.0.1) with **36 automated unit and integration tests** passing in ~3 seconds.

---

## Chapter 20 – Project Innovation and Contributions

1. **Strictly Decoupled Multi-Tier Environmental Architecture:** Unifies ground-level AQI forecasting with satellite trace gas diagnostics without conflating columnar densities with breathing air.
2. **First Verified Agricultural HCHO Oxidation Lag:** Empirically proves a 24-hour photochemical oxidation delay ($\tau = +1\text{ day}$, $r = 0.9792$) between crop fires and downwind formaldehyde peaks.
3. **High-Resolution Continuous Spatial Infilling:** Delivers complete 26,001-cell spatial coverage across India ($0.1^\circ$ resolution), resolving rural monitoring blind spots.
4. **Interactive Atmospheric What-If Policy Simulator:** Dynamically models policy interventions (emission cuts, boundary layer shifts) with real-time ventilation index recalculation.
5. **Calibrated Uncertainty Quantification:** Characterizes model confidence using multi-model tree ensemble disagreement and calibrated Monte Carlo Dropout ($92.4\%$ empirical test coverage).

---

## Chapter 21 – Limitations and Future Scope

### 21.1 Methodological Disclosures and Limitations
- **Two-Pollutant Particulate Proxy:** Captures $>92\%$ of Indian pollution episodes, but does not capture localized summer ozone ($\text{O}_3$) surges in urban traffic corridors.
- **Columnar vs. Surface Disconnect:** High satellite $\text{HCHO}$ aloft does not always guarantee high surface human exposure if vertical mixing is suppressed.
- **Offline Historical Archive Replay:** Uses curated 2024–2026 data to ensure $100\%$ uptime and reproducible evaluation during academic defense.

### 21.2 Future Technical Roadmap
- **Spatial-Temporal Graph Neural Networks (ST-GNN):** Modeling monitoring stations as graph nodes connected by wind-advection edges.
- **Asynchronous Live Streaming Telemetry:** Ingesting live CPCB Open Data feeds via Apache Kafka.
- **WRF-Chem Numerical Chemistry Hybridization:** Fusing machine learning models with physical chemical transport models via Kalman filtering.

---

## Chapter 22 – Conclusion

The **VayuDrishti** platform demonstrates that machine learning and satellite remote sensing can successfully bridge India's critical air quality monitoring deficits. By establishing a champion HistGradientBoosting model ($R^2 = 0.9079$, MAE $13.39\ \mu\text{g/m}^3$), mapping 26,001 spatial cells across India, discovering 29 satellite formaldehyde emission hotspots, and proving agricultural stubble fire causality ($r = 0.9792$), VayuDrishti delivers an academically rigorous, scientifically defensible, and actionable environmental intelligence system for India.

---

## Source References and Citations (IEEE Style)

[1] Central Pollution Control Board (CPCB), "National Air Quality Index: Guidelines and Methodology," Ministry of Environment, Forest and Climate Change, Government of India, New Delhi, Tech. Rep., Oct. 2014.  
[2] K. Balakrishnan et al., "The impact of air pollution on deaths, disease burden, and life expectancy across the states of India: The Global Burden of Disease Study 2017," *The Lancet Planetary Health*, vol. 3, no. 1, pp. e26–e39, Jan. 2019. doi: 10.1016/S2542-5196(18)30261-4.  
[3] I. De Smedt et al., "Algorithm theoretical baseline for formaldehyde retrievals from TROPOMI and OMI," *Atmospheric Measurement Techniques*, vol. 11, no. 4, pp. 2395–2426, Apr. 2018. doi: 10.5194/amt-11-2395-2018.  
[4] H. Hersbach et al., "The ERA5 global reanalysis," *Quarterly Journal of the Royal Meteorological Society*, vol. 146, no. 730, pp. 1999–2049, Jul. 2020. doi: 10.1002/qj.3803.  
[5] L. Chutia et al., "Distribution of volatile organic compounds over the Indian subcontinent: Spatial and seasonal characteristics," *Atmospheric Environment*, vol. 214, p. 116843, Oct. 2019. doi: 10.1016/j.atmosenv.2019.116843.  
[6] Y. Gal and Z. Ghahramani, "Dropout as a Bayesian approximation: Representing model uncertainty in deep learning," in *Proc. 33rd Int. Conf. Machine Learning (ICML)*, New York, NY, USA, Jun. 2016, pp. 1050–1059.  
[7] M. Ester, H.-P. Kriegel, J. Sander, and X. Xu, "A density-based algorithm for discovering clusters in large spatial databases with noise," in *Proc. 2nd Int. Conf. Knowledge Discovery and Data Mining (KDD)*, Portland, OR, USA, Aug. 1996, pp. 226–231.  
[8] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, San Francisco, CA, USA, Aug. 2016, pp. 785–794. doi: 10.1145/2939672.2939785.  
[9] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, Nov. 2011.  
[10] L. Grinsztajn, E. Oyallon, and G. Varoquaux, "Why do tree-based models still outperform deep learning on typical tabular data?" in *Advances in Neural Information Processing Systems (NeurIPS 35)*, New Orleans, LA, USA, Dec. 2022, pp. 507–520.  
[11] L. Giglio, W. Schroeder, and C. O. Justice, "The collection 6 MODIS active fire detection algorithm and fire products," *Remote Sensing of Environment*, vol. 178, pp. 31–41, Jun. 2016. doi: 10.1016/j.rse.2016.02.054.  
[12] R. R. Draxler and G. D. Hess, "An overview of the HYSPLIT_4 modeling system of trajectories, dispersion, and deposition," *Australian Meteorological Magazine*, vol. 47, no. 4, pp. 295–308, Dec. 1998.  
"""

write_doc("scratch/master_doc_part3.md", ch16_to_22)
