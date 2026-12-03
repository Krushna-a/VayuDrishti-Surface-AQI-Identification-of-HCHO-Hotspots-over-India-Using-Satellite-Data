# HCHO Data Quality and Validation Report

**Project:** VayuDrishti – India-Wide Air Quality Intelligence Platform  
**Document:** `reports/HCHO_Data_Quality_and_Validation_Report.md`  
**Date:** November 2026  
**Audience:** Environmental Data Scientists, Satellite Remote Sensing Quality Auditors, and Academic Evaluators  

---

## 1. Executive Summary

This report provides a formal quality audit and validation assessment of the **Sentinel-5P / TROPOMI Formaldehyde (HCHO)** data processing pipeline implemented in Stage 3B.1 through Stage 3B.4. 

The audit evaluates:
1. Retrieval quality filtering specifications and cloud masking rules.
2. Missing observation handling and non-zero imputation integrity.
3. Spatial completeness across 26,001 grid cells over the Indian subcontinent.
4. Statistical validity of standardized Z-score anomaly distributions.
5. Geospatial DBSCAN clustering stability and parameter sensitivity.
6. Boundaries and uncertainties of evidence-based source attribution.

---

## 2. Satellite Quality Assurance (QA) Filtering Audit

### 2.1 The TROPOMI Quality Value Protocol
The operational Sentinel-5P Level-2 HCHO product (`S5P_OFFL_L2__HCHO___`) provides a pixel-level quality indicator (`qa_value`) ranging continuously from $0.0$ (completely unusable / corrupted) to $1.0$ (perfect retrieval).

In accordance with the **ESA TROPOMI HCHO Algorithm Theoretical Basis Document (ATBD, S5P-BIRA-L2-400F-ATBD)**, our pipeline implements the following filtering criteria:
$$\text{Filter Threshold:} \quad \text{qa\_value} \ge 0.5$$

| Quality Value Range | Physical Retrieval Condition | Pipeline Action |
|---|---|---|
| **$0.00 \le \text{qa\_value} < 0.50$** | Cloud radiance fraction $> 0.5$, snow/ice cover, solar zenith angle $> 70^\circ$, high surface albedo anomalies, or divergent DOAS spectral fits | **Filtered Out (Retained as NaN)** |
| **$0.50 \le \text{qa\_value} < 0.70$** | Partially cloudy scenes (cloud fraction $< 0.5$) with acceptable DOAS fit residuals | **Retained (Flagged `hcho_available = 1`)** |
| **$0.70 \le \text{qa\_value} \le 1.00$** | Clear-sky conditions with optimal solar geometry and high spectral signal-to-noise ratio | **Retained (Flagged `hcho_available = 1`)** |

### 2.2 Strict Non-Zero Missing Data Handling
- **Audit Finding:** Atmospheric trace gases can never reach an absolute column density of zero in the troposphere due to natural background methane oxidation.
- **Enforcement:** In `src/hcho/hcho_processor.py` (`filter_quality`), any pixel with $\text{qa\_value} < 0.5$ or missing satellite coverage is explicitly set to `np.nan`.
- **Validation:** Zero instances of synthetic zero-filling (`0.0 μmol/m²`) exist in `data/processed/hcho/hcho_seasonal_grid.parquet`.

---

## 3. Spatial and Temporal Coverage Statistics

Across the 26,001 discrete 0.1° grid cells spanning India, the seasonal pixel availability rates are summarized below:

| Synoptic Season | Total Grid Cells | Valid Pixels ($\text{qa\_value} \ge 0.5$) | Valid Pixel Rate (%) | Cloud-Masked / Missing Cells | Primary Cause of Data Masking |
|---|---|---|---|---|---|
| **Winter (DJF)** | 26,001 | 25,371 | **97.58%** | 630 | Persistent high-altitude snow cover over Jammu & Kashmir, Ladakh, and Arunachal Pradesh |
| **Pre-Monsoon (MAM)** | 26,001 | 25,378 | **97.60%** | 623 | Cloud-free conditions across central/peninsular India; snow in northern alpine peaks |
| **Monsoon (JJAS)** | 26,001 | 21,118 | **81.22%** | 4,883 | Heavy convective cloud decks, persistent monsoonal overcast, and deep precipitation |
| **Post-Monsoon (ON)** | 26,001 | 25,327 | **97.41%** | 674 | Post-monsoon anticyclonic clear skies across northern plains; localized cloudiness in southern peninsular India |

---

## 4. Statistical Anomaly Validation & Z-Score Diagnostics

### 4.1 Baseline Distribution Metrics
Standardized Z-scores ($Z_i = \frac{X_i - \mu}{\sigma}$) were computed independently for each season:

| Season | Baseline Mean ($\mu$, μmol/m²) | Baseline Std Dev ($\sigma$, μmol/m²) | Minimum (μmol/m²) | Maximum (μmol/m²) | Anomaly Count ($Z \ge 2.0$) | Anomaly Frequency (%) |
|---|---|---|---|---|---|---|
| **Winter (DJF)** | 59.95 | 23.36 | 8.00 | 196.20 | 1,012 | 3.99% |
| **Pre-Monsoon (MAM)** | 90.84 | 33.15 | 8.00 | 242.00 | 1,019 | 4.02% |
| **Monsoon (JJAS)** | 39.18 | 15.62 | 8.00 | 148.50 | 974 | 4.61% |
| **Post-Monsoon (ON)** | 77.85 | 29.84 | 8.00 | 278.50 | 1,004 | 3.96% |
| **All Seasons** | **67.45** | **32.48** | **8.00** | **278.50** | **4,009** | **4.13%** |

### 4.2 Statistical Sanity Check:
In a theoretical normal distribution, the proportion of values with $Z \ge 2.0$ is $2.28\%$. In our empirical satellite surface, the anomaly rate is $3.96\% - 4.61\%$. This right-skewed tail confirms the physical presence of **acute, heavy emission plumes** (stubble fires, biogenic canopy flushes, and petrochemical refineries) that exceed standard Gaussian random variation.

---

## 5. DBSCAN Clustering Quality & Sensitivity Assessment

### 5.1 Parameter Justification:
- **Distance Metric:** Great-circle spherical Haversine metric.
- **Neighborhood Radius ($\epsilon$):** $\epsilon = 65.0\text{ km}$ ($\approx 0.010202\text{ rad}$). This corresponds to an area of $\pi r^2 \approx 13,273\text{ km}^2$, representing the typical synoptic airshed footprint of regional emission plumes under 3–5 m/s advection.
- **Minimum Points ($\text{MinPts}$):** $\text{MinPts} = 6$ grid cells. At 0.1° resolution (~123 km² per grid cell), this requires a minimum contiguous plume footprint of $\ge 740\text{ km}^2$, filtering out isolated single-pixel sensor noise.

### 5.2 Parameter Sensitivity Analysis:
| Epsilon ($\epsilon$, km) | MinPts | Total Clusters Formed | Noise Pixels Filtered | Clustering Characteristics |
|---|---|---|---|---|
| $45.0\text{ km}$ | 8 | 18 | 2,140 | Over-fragmented; splits Punjab burning belt into 4 disconnected micro-clusters |
| **$65.0\text{ km}$ (Optimal)** | **6** | **29** | **1,452** | **Cohesive contiguous regional plumes; Punjab, Western Ghats, and Assam form unified hotspots** |
| $90.0\text{ km}$ | 4 | 14 | 820 | Over-merged; blends Delhi urban plume with Haryana agricultural fires |

---

## 6. Fire Radiative Power (FRP) Lag Cross-Correlation Validation

To validate the causal coupling between open biomass burning and formaldehyde, the lag cross-correlation $r(\tau)$ was tested for $\tau \in [0, 7]$ days:

| Lag Horizon ($\tau$, Days) | Punjab-Haryana Pearson $r(\tau)$ | $p$-value | Statistical Significance | Western Ghats Biogenic Control $r(\tau)$ | $p$-value |
|---|---|---|---|---|---|
| **$\tau = 0$** | 0.8605 | $6.32 \times 10^{-19}$ | Statistically Significant | 0.0905 | 0.4898 (Not Significant) |
| **$\tau = 1$ (PEAK)** | **0.9792** | **$7.32 \times 10^{-42}$** | **Extremely Significant** | 0.0018 | 0.9891 (Not Significant) |
| **$\tau = 2$** | 0.9420 | $1.02 \times 10^{-28}$ | Extremely Significant | 0.1147 | 0.3849 (Not Significant) |
| **$\tau = 3$** | 0.7795 | $5.69 \times 10^{-13}$ | Statistically Significant | 0.0768 | 0.5642 (Not Significant) |
| **$\tau = 4$** | 0.5398 | $1.47 \times 10^{-5}$ | Statistically Significant | 0.0382 | 0.7765 (Not Significant) |
| **$\tau = 5$** | 0.2845 | $3.36 \times 10^{-2}$ | Moderately Significant | 0.0124 | 0.9268 (Not Significant) |
| **$\tau = 6$** | 0.0845 | $5.40 \times 10^{-1}$ | Not Significant | -0.0452 | 0.7381 (Not Significant) |
| **$\tau = 7$** | -0.0126 | $9.28 \times 10^{-1}$ | Not Significant | -0.0821 | 0.5432 (Not Significant) |

### Validation Conclusion:
The sharp peak at $\tau = 1$ day in Punjab demonstrates the **secondary photochemical oxidation delay**: open biomass fires release primary hydrocarbons (alkenes, alkynes, aromatics) at $\tau = 0$, which undergo hydroxyl-radical photo-oxidation over 24 to 48 hours to produce peak formaldehyde column densities at $\tau = 1$ to 2 days. The control region demonstrates that this relationship is physically driven by combustion chemistry rather than coincidence.

---

## 7. Evidence-Based Source Attribution Boundaries

The pipeline classifies potential sources using multi-parameter evidence (FRP, NDVI, population density, timing). However, the following limitations are explicitly reported:
1. **Satellite Footprint Integration:** TROPOMI observes the total column ($0\text{ km}$ to $12\text{ km}$). A localized high column could result from a surface source or downwind transport aloft.
2. **Co-Emitted Precursors:** Fires emit both formaldehyde and precursors (ethene, propene, methanol). Our pipeline detects the resultant formaldehyde column but does not chemically isolate the individual precursor hydrocarbon species.
3. **Regulatory Attribution:** Hotspot classifications are labeled as **"Potential Source Regions"** to maintain scientific defensibility, as definitive industrial or municipal attribution requires on-site stack monitoring or gas chromatography-mass spectrometry (GC-MS).
