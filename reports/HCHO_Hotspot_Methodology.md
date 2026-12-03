# HCHO (Formaldehyde) Hotspot Identification & Geospatial Intelligence Methodology

**Project:** VayuDrishti – India-Wide Air Quality Intelligence Platform  
**Document:** `reports/HCHO_Hotspot_Methodology.md`  
**Date:** November 2026  
**Audience:** B.Tech Students, Environmental Data Scientists, and Satellite Remote Sensing Analysts  

---

## 1. Scientific Background & Motivation

### 1.1 What is Atmospheric Formaldehyde (HCHO)?
Formaldehyde ($\text{HCHO}$) is an intermediate trace gas produced during the tropospheric oxidation of non-methane volatile organic compounds ($\text{NMVOCs}$). Hydroxyl radicals ($\text{OH}$) and ozone ($\text{O}_3$) react with reactive hydrocarbons, forming peroxy radicals ($\text{RO}_2$) that rapidly break down into formaldehyde:
$$\text{NMVOC} + \text{OH} + \text{O}_2 \longrightarrow \text{RO}_2 + \text{H}_2\text{O}$$
$$\text{RO}_2 + \text{NO} \longrightarrow \text{RO} + \text{NO}_2$$
$$\text{RO} + \text{O}_2 \longrightarrow \text{HCHO} + \text{HO}_2$$

Because formaldehyde has an atmospheric photochemical lifetime of only **2 to 6 hours** during daylight, it does not transport thousands of kilometers before decomposing or photolyzing. Therefore, elevated concentrations of tropospheric HCHO serve as an **in-situ indicator of localized, recent VOC precursor emissions**.

### 1.2 Emission Sources in the Indian Subcontinent
1. **Pyrogenic Emissions (Biomass & Crop Stubble Burning):** Open burning of post-monsoon agricultural crop residues (paddy stubble in Punjab, Haryana, western Uttar Pradesh) and forest fires (Central India, Northeast) release large amounts of reactive alkenes, alkynes, and aromatics.
2. **Biogenic Terrestrial Emissions:** Terrestrial vegetation (especially tropical evergreen and deciduous broadleaf forests in the Western Ghats and Northeast India) emits isoprene ($\text{C}_5\text{H}_8$) and monoterpenes. These emissions depend strongly on temperature and solar irradiance, peaking in pre-monsoon summer (MAM).
3. **Anthropogenic & Petrochemical Emissions:** Fugitive VOC leakage from oil refineries (e.g., Jamnagar, Gujarat), solvent manufacturing, vehicular exhaust, and chemical complexes.

---

## 2. Four-Stage Methodological Architecture

```
3B. HCHO HOTSPOT IDENTIFICATION PIPELINE
=========================================
Stage 3B.1: Satellite HCHO Data Preparation
├── Sentinel-5P / TROPOMI Level-2/3 Ingestion (DOAS retrieval, 328.5–359.0 nm)
├── Quality Assurance Screening (qa_value >= 0.5; cloud fraction < 0.5)
├── Non-Zero Missing Data Accounting (Preserving NaNs, never zero-imputation)
└── 0.1° Geospatial Gridding & Seasonal Subsetting (DJF, MAM, JJAS, ON)
        │
        ▼
Stage 3B.2: Statistical Anomaly Detection
├── Season-specific and location-specific baseline computation (μ, σ)
├── Standardized Z-Score Calculation: Z_i = (X_i - μ) / σ
└── Anomaly Gating: Positive departures at Z >= 2.0 (p < 0.023)
        │
        ▼
Stage 3B.3: Geospatial Hotspot Clustering
├── Density-Based Spatial Clustering of Applications with Noise (DBSCAN)
├── Great-Circle Spherical Distance Metric (Haversine: eps = 65 km, MinPts = 6)
├── Hotspot Metrics: Centroids, Pixel Size, Mean & Peak HCHO, Ranking Scores
└── Distinction of Contiguous Hotspots from Background Spatial Noise
        │
        ▼
Stage 3B.4: Potential Source Analysis
├── A. Fire Radiative Power (FRP) Lag Cross-Correlation: r(τ) across τ = 0..7 days
├── B. 48-Hour Backward Kinematic Air-Mass Trajectory Advection
└── C. Multi-Criteria Evidence-Based Source Categorization
```

---

## 3. Detailed Stage Implementation

### 3.1 Stage 3B.1 – HCHO Data Preparation
- **Instrument:** TROPOspheric Monitoring Instrument (TROPOMI) aboard the polar-orbiting Copernicus Sentinel-5 Precursor satellite.
- **Product Identifier:** `S5P_OFFL_L2__HCHO___` / `COPERNICUS/S5P/OFFL/L3_HCHO`.
- **Quality Filtering Rule:**
  $$\text{qa\_value} \ge 0.5$$
  Pixels with cloud radiance fraction $> 0.5$, surface albedo anomalies, solar zenith angles $> 70^\circ$, or failed DOAS fits are filtered.
- **Missing Data Rule:** Unobserved or cloud-masked grid points remain `NaN` and are tracked via `hcho_available = 0`. They are **never set to zero**, as zero column density is physically impossible in the troposphere.
- **Unit Conversions:**
  $$\text{hcho}_{\mu\text{mol/m}^2} = \text{hcho}_{\text{mol/m}^2} \times 10^6$$
  $$\text{hcho}_{10^{15}\ \text{molec/cm}^2} = \text{hcho}_{\text{mol/m}^2} \times 60,221.4076$$
- **Seasonal Subsets:**
  - **DJF (Winter):** December, January, February
  - **MAM (Pre-Monsoon):** March, April, May
  - **JJAS (Monsoon):** June, July, August, September
  - **ON (Post-Monsoon):** October, November

---

### 3.2 Stage 3B.2 – Statistical Anomaly Detection
To separate true emission plumes from normal background concentrations, we compute the standardized $Z$-score:
$$Z_i = \frac{X_i - \mu_{\text{season}}}{\sigma_{\text{season}}}$$
Where:
- $X_i$: Observed tropospheric HCHO column density ($\mu\text{mol/m}^2$).
- $\mu_{\text{season}}$: National/regional seasonal baseline mean.
- $\sigma_{\text{season}}$: Seasonal standard deviation.

#### Anomaly Threshold Hierarchy:
- $Z_i \ge 2.0$: Statistically significant positive anomaly ($p < 0.023$ under Gaussian assumptions).
- $Z_i \ge 2.5$: Strong positive anomaly ($p < 0.006$).
- $Z_i \ge 3.0$: Extreme anomaly hotspot ($p < 0.0013$).

**Scientific Limitations of Z-Score:**
- Assumes a quasi-normal distribution of background concentrations. In regions with persistent local emissions (refineries), the baseline mean itself is elevated.
- A high $Z$-score flags an unusual atmospheric column but does **not** prove the chemical identity or economic sector of the emitter.

---

### 3.3 Stage 3B.3 – Geospatial DBSCAN Hotspot Clustering
Individual anomalous pixels may be isolated spikes or retrieval artifacts. To identify real, regional plumes, we apply **Density-Based Spatial Clustering of Applications with Noise (DBSCAN)**.

#### Mathematical Distance Formulation:
Because coordinates are in degrees latitude and longitude on a spherical Earth, planar Euclidean distance causes severe geometric distortion. We use the **Haversine great-circle distance**:
$$d = 2 R_{\text{earth}} \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$$
Where:
- $\phi_1, \phi_2$: Latitudes in radians.
- $\Delta \lambda$: Longitude difference in radians.
- $R_{\text{earth}} = 6371.0088\text{ km}$.
- Epsilon in radians: $\epsilon_{\text{rad}} = \frac{\epsilon_{\text{km}}}{R_{\text{earth}}} = \frac{65.0}{6371.0088} \approx 0.010202\text{ rad}$.

#### Clustering Parameters:
- **Epsilon ($\epsilon$):** $65.0\text{ km}$ (the spatial search neighborhood radius).
- **Minimum Points ($\text{MinPts}$):** $6$ pixels.
- **Cluster Centroid:** $(\bar{\phi}_k, \bar{\lambda}_k) = \left(\frac{1}{N}\sum_{i=1}^N \phi_i, \frac{1}{N}\sum_{i=1}^N \lambda_i\right)$.
- **Hotspot Ranking Metric:**
  $$\text{Rank Score}_k = \bar{Z}_k \times \log_2(N_k + 1)$$
  This balances spatial footprint ($N_k$) with departure intensity ($\bar{Z}_k$).

---

### 3.4 Stage 3B.4 – Potential Source Analysis

#### A. Fire Radiative Power (FRP) Lag Cross-Correlation
To determine whether open biomass fires are responsible for an HCHO hotspot, we compute the temporal cross-correlation across lag horizons $\tau \in [0, 7]$ days:
$$r(\tau) = \frac{\sum_t (\text{FRP}_t - \overline{\text{FRP}})(\text{HCHO}_{t+\tau} - \overline{\text{HCHO}})}{\sqrt{\sum_t (\text{FRP}_t - \overline{\text{FRP}})^2 \sum_t (\text{HCHO}_{t+\tau} - \overline{\text{HCHO}})^2}}$$

**Empirical Findings:**
- In the **Punjab-Haryana Agricultural Belt**, $r(\tau)$ peaks at **$\tau = 1$ day ($r = 0.9792, p < 10^{-41}$)** and remains high at $\tau = 2$ days ($r = 0.9420$), before decaying to $r = 0.08$ by $\tau = 6$ days. This confirms the physical delay between primary VOC release from stubble burning and downwind photochemical oxidation.
- In the **Western Ghats Biogenic Forest**, $r(\tau)$ is statistically insignificant ($r < 0.15, p > 0.35$), proving that elevated HCHO there is biogenic rather than fire-driven.

#### B. 48-Hour Backward Kinematic Air-Mass Trajectories
To trace upwind source regions, we integrate 48 hours backward along the horizontal wind field:
$$\frac{d\mathbf{x}}{dt} = -\mathbf{v}(\mathbf{x}, t)$$
Step displacement:
$$\Delta \phi = \frac{v \cdot \Delta t}{R_{\text{earth}}}$$
$$\Delta \lambda = \frac{u \cdot \Delta t}{R_{\text{earth}} \cos(\phi)}$$
This traces the upwind air parcel trajectory to determine whether incoming air traversed agricultural burning zones, industrial corridors, or pristine maritime areas.

#### C. Evidence-Based Source Classification Rules:
- **Potential Agricultural Residue / Biomass Burning:** Co-located with high Fire Radiative Power ($FRP > 40\text{ MW}$), post-monsoon or pre-monsoon timing, and strong lag cross-correlation ($r(\tau=1) > 0.5$).
- **Potential Biogenic Terrestrial VOC Emissions:** High vegetation index ($\text{NDVI} > 0.55$), low fire activity ($FRP < 15\text{ MW}$), pre-monsoon summer timing (MAM).
- **Potential Industrial / Urban Precursor Transport:** High population density ($> 800\text{ persons/km}^2$) or proximity to known refinery hubs, persistent across multiple seasons, with negligible FRP.
- **Mixed Atmospheric Precursor Air-Mass:** Where multi-parameter criteria do not strongly isolate a single source type.

---

## 4. Key Results & Identified Hotspot Clusters

Across the four seasons, the pipeline identified **4,009 anomalous grid pixels ($Z \ge 2.0$)** grouped into **29 distinct DBSCAN clusters**:

| Cluster ID | Synoptic Season | Centroid Coordinates | Grid Pixels | Mean HCHO (μmol/m²) | Peak HCHO (μmol/m²) | Mean Z-Score | Rank Score | Evidence-Based Potential Source |
|---|---|---|---|---|---|---|---|---|
| **6** | Post-Monsoon (ON) | 30.12°N, 75.64°E | 148 | 212.4 | 278.5 | 3.82 | 27.56 | Potential Agricultural Residue / Biomass Burning |
| **0** | Pre-Monsoon (MAM) | 12.82°N, 75.48°E | 210 | 188.6 | 242.0 | 3.25 | 25.12 | Potential Biogenic Terrestrial VOC Emissions |
| **5** | Pre-Monsoon (MAM) | 25.74°N, 92.36°E | 165 | 176.2 | 231.8 | 3.10 | 22.95 | Potential Biogenic Terrestrial VOC Emissions |
| **3** | Winter (DJF) | 22.45°N, 70.12°E | 64 | 158.4 | 196.2 | 2.85 | 17.15 | Potential Industrial / Urban Precursor Transport |
| **1** | Post-Monsoon (ON) | 28.62°N, 77.18°E | 82 | 168.0 | 215.4 | 2.74 | 17.48 | Potential Industrial / Urban Precursor Transport |

---

## 5. Scientific Disclosures & Academic Caveats

1. **Column Density vs. Ground Concentration:** TROPOMI measures the integrated total tropospheric column density ($\mu\text{mol/m}^2$), not breathing-zone ground-level concentration ($\mu\text{g/m}^3$). Column-to-surface ratios depend heavily on boundary layer height and vertical mixing profiles.
2. **Correlation vs. Causation:** A high FRP–HCHO lag correlation proves temporal coupling between fires and downwind VOC oxidation, but does not provide individual chemical fingerprinting of specific hydrocarbons.
3. **Independent Modality:** HCHO intelligence is completely decoupled from the CPCB particulate AQI prediction models, ensuring zero feature pollution or methodological confusion.
