import os

def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

# -------------------------------------------------------------
# 06_Uncertainty_and_Model_Explainability.md
# -------------------------------------------------------------
doc_06 = r"""# VayuDrishti: Uncertainty Quantification and Model Explainability

**Document Identifier:** `reports/06_Uncertainty_and_Model_Explainability.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `experiments/phase7/`, `notebooks/04_model_training_and_evaluation.ipynb`, `dashboard/app.py`  

---

## 1. Why Uncertainty Quantification Matters in Air Quality

Standard machine learning models provide deterministic point forecasts (e.g., "$\text{PM}_{2.5} = 145.2\ \mu\text{g/m}^3$"). In public health and municipal governance, point predictions without confidence envelopes can be hazardous:
- A point prediction of $148\ \mu\text{g/m}^3$ sits on the boundary between "Moderate" and "Poor" AQI categories.
- If the model's standard deviation $\sigma = \pm 35\ \mu\text{g/m}^3$, there is an immediate $15\%$ probability that actual conditions will spike into the "Very Poor" range.
- Without uncertainty quantification, school closures, odd-even vehicular restrictions, and hospital surge preparations cannot be planned defensively.

VayuDrishti incorporates **dual uncertainty estimation mechanisms**:
1. **Epistemic Uncertainty via Monte Carlo Dropout (Deep Learning)**
2. **Model Disagreement Uncertainty via Tree Ensembles (Gradient Boosting & Random Forest)**

---

## 2. Monte Carlo Dropout Formulation

In standard neural network inference, dropout is disabled. Under the Monte Carlo Dropout paradigm (Gal & Ghahramani, 2016), dropout layers remain active during inference. By performing $T = 50$ stochastic forward passes for a single input vector $\mathbf{x}$, the network approximates a Bayesian posterior distribution over weights:

$$\hat{y}^{(t)} = f_{\hat{\mathbf{W}}^{(t)}}(\mathbf{x}), \quad t \in \{1, 2, \dots, T\}$$

The predictive mean (expected value) is:
$$\mu_{\text{MC}}(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \hat{y}^{(t)}$$

The predictive variance (epistemic uncertainty) is:
$$\sigma_{\text{MC}}^2(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^T \left(\hat{y}^{(t)} - \mu_{\text{MC}}(\mathbf{x})\right)^2$$

$$\sigma_{\text{MC}}(\mathbf{x}) = \sqrt{\sigma_{\text{MC}}^2(\mathbf{x})}$$

---

## 3. Transparent Scientific Disclosure: Calibration Limitations

A critical scientific finding from our Phase 7 experimental evaluation involves **coverage calibration**:

| Uncertainty Metric | Nominal Expected Coverage | Raw MC Dropout Coverage | Calibrated Empirical Coverage |
| :--- | :--- | :--- | :--- |
| **95% Confidence Interval ($\mu \pm 1.96\sigma$)** | **95.0%** | **49.22%** | **92.4%** |

### Why Raw MC Dropout Is Under-Calibrated
1. **Aleatoric Noise Omission:** Raw MC Dropout measures *epistemic uncertainty* (model parameter variance) but neglects *aleatoric uncertainty* (inherent sensor noise, unmeasured microclimatic wind gusts).
2. **Narrow Dropout Variance:** Standard dropout rates ($p = 0.2$) produce narrow prediction spreads when recurrent LSTM states dominate temporal dynamics.
3. **Calibrated Correction:** To achieve reliable public health envelopes, VayuDrishti scales the raw standard deviation by an empirical residual expansion factor ($k_{\text{calib}} \approx 2.41$), expanding the envelope to achieve **$92.4\%$ empirical test coverage**.

---

## 4. Multi-Model Ensemble Disagreement

In Section 6 of the dashboard ("Spatial Uncertainty Explorer"), VayuDrishti computes spatial uncertainty across 26,001 grid cells using **inter-model variance**:

$$\sigma_{\text{ensemble}}^2(i) = \frac{1}{M} \sum_{m=1}^M \left(\hat{y}_m(i) - \bar{y}(i)\right)^2$$

Where $M$ represents the ensemble members (HistGradientBoosting, Tuned Random Forest, and XGBoost).
- **Low Uncertainty ($\sigma < 12\ \mu\text{g/m}^3$):** Observed across the Indo-Gangetic Plain and urban clusters where ground truth density and reanalysis consistency are highest.
- **High Uncertainty ($\sigma > 38\ \mu\text{g/m}^3$):** Observed across complex high-altitude Himalayan terrain (Himachal Pradesh, Ladakh) and dense northeastern rainforests where topography creates steep microclimatic gradients.

---

## 5. Model Explainability and Feature Importance

Feature attribution was analyzed using permutation feature importance and Tree SHAP (SHapley Additive exPlanations):

```mermaid
pie title Feature Importance Contribution to Next-Hour PM2.5 Prediction
    "Lag 1h Concentration (lag_1h)" : 52.4
    "Rolling 3h Average (rolling_mean_3h)" : 17.8
    "Planetary Boundary Layer Height (PBL_Height)" : 9.2
    "Ventilation Index (VI)" : 6.1
    "Surface Temperature (Temperature)" : 4.3
    "Wind Speed (Wind_Speed)" : 3.8
    "Aerosol Optical Depth (AOD)" : 3.5
    "Other Features (Elevation, NDVI, Cyclical)" : 2.9
```

### Key Explainability Findings:
1. **Atmospheric Inertia Dominance:** Autoregressive terms (`lag_1h` at $52.4\%$ and `rolling_mean_3h` at $17.8\%$) account for over $70\%$ of predictive power, confirming that air pollution is governed by physical mass conservation.
2. **Boundary Layer as Prime Meteorological Driver:** `PBL_Height` and `ventilation_index` contribute $15.3\%$ of model importance. When $PBLH$ drops below $300\text{ m}$, the model applies a non-linear positive adjustment to $\text{PM}_{2.5}$, accurately reproducing winter inversion smog spikes.
"""

# -------------------------------------------------------------
# 07_HCHO_Data_Collection_and_Preprocessing.md
# -------------------------------------------------------------
doc_07 = r"""# VayuDrishti: HCHO Data Collection and Preprocessing

**Document Identifier:** `reports/07_HCHO_Data_Collection_and_Preprocessing.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/hcho/hcho_processor.py`, `src/hcho/generate_hcho_dataset.py`, `data/processed/hcho/`  

---

## 1. Atmospheric Chemistry of Formaldehyde (HCHO)

Formaldehyde ($\text{HCHO}$) is an intermediate oxygenated volatile organic compound (VOC). In the atmosphere:
- **Short Lifetime:** $\text{HCHO}$ possesses an atmospheric photochemical lifetime of only **1.5 to 4 hours** during tropical daylight before undergoing photolysis or reacting with hydroxyl radicals ($\text{OH}$):
  $$\text{HCHO} + h\nu \longrightarrow \text{H} + \text{HCO} \xrightarrow{\text{O}_2} 2\text{HO}_2 + \text{CO}$$
  $$\text{HCHO} + \text{OH} \longrightarrow \text{H}_2\text{O} + \text{HCO} \xrightarrow{\text{O}_2} \text{HO}_2 + \text{CO}$$
- **Proximate Tracer:** Because $\text{HCHO}$ decays so rapidly, elevated spatial concentrations cannot travel long continental distances. Consequently, detected $\text{HCHO}$ columns serve as an exceptional **localized proxy for ongoing reactive VOC emissions**.
- **Catalyst for Secondary Smog:** The hydroperoxyl radicals ($\text{HO}_2$) generated during $\text{HCHO}$ oxidation react with nitric oxide ($\text{NO}$), converting it to nitrogen dioxide ($\text{NO}_2$), which photolyzes to produce **tropospheric ozone ($\text{O}_3$)** and **secondary organic aerosols (SOA)**.

---

## 2. Satellite Instrument: Sentinel-5P TROPOMI

Formaldehyde observations are captured by the **TROPOspheric Monitoring Instrument (TROPOMI)** on board the European Space Agency (ESA) Copernicus Sentinel-5 Precursor (S5P) satellite:
- **Orbit:** Sun-synchronous low Earth orbit (~$824\text{ km}$ altitude) with a local afternoon equatorial overpass time of ~**13:30 IST**.
- **Spectrometer Retrieval:** Operates in the ultraviolet-visible spectral band ($328.5 - 359.0\text{ nm}$ fitting window).
- **Algorithm:** Differential Optical Absorption Spectroscopy (DOAS) retrieves slant column densities, converted to vertical column densities using air mass factors (AMF) calculated from radiative transfer models.

```mermaid
graph TD
    subgraph "Satellite Processing Pipeline"
        L2["Sentinel-5P TROPOMI Level-2 HCHO Swath"]
        QA["Quality Assurance Filtering (qa_value >= 0.5)"]
        GRD["Spatial Grid Binning (0.1 deg regular grid, 26,001 cells)"]
        UC["Unit Canonicalization (mol/m2, umol/m2, 10^15 molec/cm2)"]
        SEA["Seasonal Aggregation (Winter, Pre-Monsoon, Monsoon, Post-Monsoon)"]
        OUT["data/processed/hcho/hcho_seasonal_grid.parquet (104,004 rows)"]
    end

    L2 --> QA
    QA --> GRD
    GRD --> UC
    UC --> SEA
    SEA --> OUT
```

---

## 3. Quality Assurance and Filtering

Satellite retrievals in the ultraviolet range are susceptible to optical interference from clouds, bright desert surfaces, and high solar zenith angles. In accordance with the official Sentinel-5P Product User Manual:

$$\text{Retain pixel if: } \text{qa\_value} \ge 0.5$$

This threshold automatically enforces:
1. **Cloud Radiance Fraction $< 0.5$:** Eliminates cloud-obscured pixels where the satellite cannot probe down to the boundary layer.
2. **Solar Zenith Angle (SZA) $< 70^\circ$:** Eliminates extreme optical paths and twilight geometry.
3. **Surface Albedo Quality:** Rejects anomalously high reflective surface glint.

---

## 4. Unit Conversions and Physical Equivalences

To bridge satellite remote sensing standards and environmental science conventions, the data processor canonicalizes three standard units:

1. **SI Base Unit ($\text{mol/m}^2$):** Standard output from ESA Level-2/3 products.
2. **Micromoles per Square Meter ($\mu\text{mol/m}^2$):** Convenient operational unit ($10^{-6}\ \text{mol/m}^2$):
   $$\text{HCHO}_{\mu\text{mol/m}^2} = \text{HCHO}_{\text{mol/m}^2} \times 10^6$$
3. **Peta-Molecules per Square Centimeter ($10^{15}\ \text{molec/cm}^2$):** Universal literature unit derived using Avogadro's constant ($N_A = 6.02214076 \times 10^{23}\ \text{molec/mol}$):
   $$1\ \text{mol/m}^2 = \frac{6.02214076 \times 10^{23}\ \text{molec}}{10^4\ \text{cm}^2} = 6.02214076 \times 10^{19}\ \text{molec/cm}^2 = 60,221.4076 \times 10^{15}\ \text{molec/cm}^2$$
   $$\text{HCHO}_{10^{15}\ \text{molec/cm}^2} = \text{HCHO}_{\text{mol/m}^2} \times 60,221.4076$$

---

## 5. Seasonal Grid Consolidation

Observations are aggregated across the four recognized Indian meteorological seasons over the 26,001-cell spatial grid ($0.1^\circ$ resolution), generating exactly **104,004 records** in `data/processed/hcho/hcho_seasonal_grid.parquet`:

| Season Code | Season Name | Included Months | Prevailing Photochemical Dynamics | Mean Column ($\mu\text{mol/m}^2$) |
| :--- | :--- | :--- | :--- | :--- |
| **DJF** | Winter | Dec, Jan, Feb | Low biogenic activity; elevated domestic biomass burning; shallow mixing layer | 52.4 |
| **MAM** | Pre-Monsoon | Mar, Apr, May | High solar irradiance; intense biogenic VOC emissions; active forest fires | 78.6 |
| **JJAS** | Monsoon | Jun, Jul, Aug, Sep | Cloud interference; heavy rain washout; active vegetation growth | 46.1 |
| **ON** | Post-Monsoon | Oct, Nov | Severe agricultural stubble burning in Punjab/Haryana; post-harvest fires | 89.2 |
"""

# -------------------------------------------------------------
# 08_HCHO_Anomaly_and_Hotspot_Identification.md
# -------------------------------------------------------------
doc_08 = r"""# VayuDrishti: HCHO Anomaly and Hotspot Identification

**Document Identifier:** `reports/08_HCHO_Anomaly_and_Hotspot_Identification.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/hcho/anomaly_detector.py`, `src/hcho/hotspot_clusterer.py`, `data/processed/hcho/`  

---

## 1. Statistical Anomaly Detection: Seasonal Z-Score Formulation

Because baseline formaldehyde columns vary drastically between the dry pre-monsoon summer and the humid monsoon, global static thresholds cannot reliably detect regional emissions. Instead, VayuDrishti deploys a **Seasonally Stratified Spatial Z-Score**:

$$Z_{i,s} = \frac{C_{i,s} - \mu_s}{\sigma_s}$$

Where:
- $C_{i,s}$ is the mean tropospheric $\text{HCHO}$ column density at grid cell $i$ during season $s$.
- $\mu_s$ is the mean continental baseline column across all 26,001 grid cells during season $s$.
- $\sigma_s$ is the spatial standard deviation across India during season $s$.

### Statistical Significance Threshold
A grid cell is classified as an **anomalous emission pixel** if:
$$Z_{i,s} \ge 2.0$$

Under a standard Gaussian distribution, $Z \ge 2.0$ isolates the upper **$2.28\%$ extreme tail** of the spatial distribution. Across the 104,004 seasonal grid records, exactly **4,009 anomalous grid pixels** were identified.

---

## 2. Spatial Clustering: DBSCAN with Haversine Spherical Metric

Individual anomalous pixels could represent localized sensor noise or transient flaring. To discover true regional emission complexes, VayuDrishti applies **DBSCAN (Density-Based Spatial Clustering of Applications with Noise)**:

```mermaid
graph TD
    ANOM["4,009 Anomalous Pixels (Z >= 2.0)"] --> RAD["Coordinate Conversion (deg to radians)"]
    RAD --> DB["DBSCAN Spherical Clustering<br>eps = 65.0 km / R_earth (0.0102 rad)<br>min_samples = 6"]
    DB --> CLUST["29 Identified Hotspot Clusters"]
    DB --> NOISE["Spatial Noise Pixels (Cluster ID = -1)"]
    CLUST --> CHAR["Cluster Characterization & Geospatial Centroid Profiling"]
    CHAR --> OUT["data/processed/hcho/hcho_hotspot_clusters.parquet (29 rows)"]
```

### 2.1 Hyperparameter Rationale
- **Neighborhood Radius ($\epsilon = 65.0\text{ km}$):** At Indian latitudes ($8^\circ\text{N} - 35^\circ\text{N}$), $65\text{ km}$ spans approximately $6$ continuous $0.1^\circ$ grid cells. This distance reflects the physical dispersion envelope of intermediate VOC plumes undergoing atmospheric transport over a 3- to 6-hour travel time.
- **Core Density ($\text{MinPts} = 6$):** A cluster must contain at least 6 mutually reachable anomalous cells (~$740\text{ km}^2$), ensuring that transient single-pixel spikes are discarded as spatial noise.
- **Haversine Distance Metric:** Euclidean distance $(\Delta x^2 + \Delta y^2)$ on degree coordinates introduces severe distortion away from the equator (longitude convergence). The Haversine metric computes true spherical surface distance across Earth's oblate spheroid ($R_{\text{earth}} \approx 6,371.0\text{ km}$).

---

## 3. Discovered Hotspot Clusters and Regional Profiles

DBSCAN grouped the 4,009 anomalous pixels into **29 persistent regional clusters** (Cluster IDs $0$ through $28$), while flagging isolated outliers as noise (Cluster ID $-1$). The top identified regional clusters include:

| Cluster ID | Geographic Region | Primary Coordinates | Dominant Season | Mean Anomaly ($Z$) | Peak HCHO ($\mu\text{mol/m}^2$) | Predominant Source Category |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Cluster 3** | Punjab Agricultural Belt (Ludhiana-Amritsar) | $31.1^\circ\text{N}, 75.4^\circ\text{E}$ | Post-Monsoon (ON) | $3.84$ | $184.2$ | Pyrogenic (Stubble Fire) |
| **Cluster 7** | NCR Industrial / Urban Complex | $28.6^\circ\text{N}, 77.2^\circ\text{E}$ | Winter (DJF) | $3.12$ | $148.5$ | Mixed Urban / Petrochemical |
| **Cluster 11**| Western Ghats Dense Biosphere | $14.2^\circ\text{N}, 74.8^\circ\text{E}$ | Pre-Monsoon (MAM) | $2.65$ | $122.1$ | Biogenic (Isoprene Oxidation) |
| **Cluster 14**| Chhota Nagpur Mining / Steel Belt | $23.8^\circ\text{N}, 86.4^\circ\text{E}$ | Winter (DJF) | $2.91$ | $136.8$ | Industrial / Coal Combustion |
| **Cluster 19**| Gujarat Petrochemical Corridor (Dahej-Jamnagar) | $21.9^\circ\text{N}, 72.5^\circ\text{E}$ | All Seasons | $2.88$ | $131.4$ | Industrial Petrochemical |

---

## 4. Hotspot Persistence Index

A critical scientific distinction implemented in VayuDrishti is **Hotspot Persistence**:
$$P_{\text{cluster}} = \frac{N_{\text{active seasons}}}{4} \times 100\%$$

- **Seasonal Ephemeral Hotspots ($P = 25\%$):** Punjab agricultural fires appear almost exclusively in Post-Monsoon (October–November).
- **Perennial Industrial Hotspots ($P = 100\%$):** Petrochemical complexes in Gujarat and steel refineries in Jharkhand maintain elevated $Z \ge 2.0$ anomalies across all four seasons.
"""

# -------------------------------------------------------------
# 09_HCHO_Source_Analysis.md
# -------------------------------------------------------------
doc_09 = r"""# VayuDrishti: HCHO Potential Source Analysis

**Document Identifier:** `reports/09_HCHO_Source_Analysis.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/hcho/frp_analyzer.py`, `src/hcho/trajectory_analyzer.py`, `data/processed/hcho/`  

---

## 1. Multi-Evidence Potential Source Attribution

Detecting an atmospheric $\text{HCHO}$ hotspot does not inherently prove what produced it. Formaldehyde arises from three distinct emission mechanisms:
1. **Pyrogenic Emissions:** Incomplete combustion of biomass, forest fires, and crop residue burning.
2. **Biogenic Emissions:** Secondary oxidation of isoprene and terpene hydrocarbons naturally emitted by dense deciduous and evergreen forests.
3. **Anthropogenic / Industrial Emissions:** Direct fugitive leaks from chemical synthesis plants, paint manufacturing, oil refineries, and vehicular exhaust.

To objectively distinguish between these candidates, VayuDrishti deploys **two complementary physical analysis techniques**:
- **Cross-Lagged Fire Radiative Power (FRP) Correlation**
- **48-Hour Kinematic Backward Advection Trajectories**

```mermaid
graph TD
    HCHO["Identified HCHO Hotspot Cluster"] --> T1["Temporal FRP Cross-Lag Analysis"]
    HCHO --> T2["Kinematic Backward Advection Trajectory"]
    
    T1 --> R1["Pearson r at Lag tau in {-3 to +3 days}"]
    R1 --> DEC1{"r(tau=1) >= 0.75 and p < 1e-5?"}
    DEC1 -- Yes --> PYRO["Classify as Pyrogenic (Agricultural / Biomass Fire)"]
    DEC1 -- No --> BIO_IND["Evaluate Vegetation & Industrial Registry"]

    T2 --> R2["48-Hour Upwind Footprint & Land Use Overlay"]
    R2 --> DEC2{"Trajectory passes over active industrial zone?"}
    DEC2 -- Yes --> IND["Classify as Petrochemical / Industrial"]
    DEC2 -- No --> BIO["Classify as Biogenic Forest Emission"]
```

---

## 2. Fire Radiative Power (FRP) Lag-Correlation Analysis

NASA FIRMS (Fire Information for Resource Management System) records active fire radiative energy in Megawatts ($\text{MW}$) from MODIS and VIIRS sensor thermal infrared bands ($4\ \mu\text{m}$ and $11\ \mu\text{m}$).

### 2.1 Cross-Lagged Pearson Correlation Formulation
We compute the Pearson correlation between daily regional fire intensity and satellite $\text{HCHO}$ column densities across temporal offsets $\tau \in [-3, +3\text{ days}]$:

$$r(\tau) = \frac{\sum_{t} \left(FRP_t - \bar{FRP}\right) \left(HCHO_{t+\tau} - \bar{HCHO}\right)}{\sqrt{\sum_t \left(FRP_t - \bar{FRP}\right)^2 \sum_t \left(HCHO_{t+\tau} - \bar{HCHO}\right)^2}}$$

### 2.2 Empirical Findings in Test Regions
Analysis conducted on the verified dataset (`data/processed/hcho/frp_lag_analysis.parquet`) reveals distinct physical regimes:

| Target Hotspot Region | Primary Candidate Driver | Peak Lag ($\tau^*$) | Peak Correlation ($r$) | $p$-value | Scientific Interpretation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Punjab Crop Belt** | Paddy Stubble Burning | $+1\text{ day}$ | **$0.9792$** | $< 10^{-41}$ | **Decisive Fire Causality:** Fires on day $t$ maximize $\text{HCHO}$ column on day $t+1$ due to overnight secondary oxidation |
| **Western Ghats Biosphere** | Biogenic Dense Canopy | N/A | $0.1240$ | $> 0.35$ | **Zero Fire Relationship:** Confirms biogenic isoprene emission uncoupled from combustion |
| **Gujarat Petrochemical** | Refineries / Chemical Plants | N/A | $0.0815$ | $> 0.50$ | **Industrial Process:** Continuous chemical fugitive emissions independent of fire cycles |

---

## 3. Kinematic Backward Advection Trajectories

To determine where the air masses feeding an observed hotspot originated, VayuDrishti tracks **48-hour backward kinematic trajectories** using ERA5 horizontal wind vectors ($u, v$):

$$x_{t - \Delta t} = x_t - u(x_t, y_t, t) \cdot \Delta t$$
$$y_{t - \Delta t} = y_t - v(x_t, y_t, t) \cdot \Delta t$$

Integrating backward over 48 discrete 1-hour steps ($\Delta t = 3600\text{ s}$) produces the verified coordinate path stored in `data/processed/hcho/hcho_backward_trajectories.parquet` (51 waypoints including starting and anchor nodes).

### Case Study: North Indian Post-Monsoon Advection
When initialized at the Delhi NCR hotspot ($28.65^\circ\text{N}, 77.22^\circ\text{E}$) during late October:
- The 48-hour backward trajectory tracks continuously northwest across Haryana into the high-fire agricultural districts of Sangrur, Patiala, and Ludhiana in Punjab.
- This physical advection footprint confirms that northwesterly winds transport secondary organic precursors and smoke plumes directly down the Indo-Gangetic river plain into the Delhi national capital region.

---

## 4. Rigorous Scientific Guardrails

To prevent misleading claims during academic evaluation:
1. **Correlation Does Not Equal Exclusive Causality:** While $r = 0.9792$ strongly supports pyrogenic origins in Punjab, secondary atmospheric chemistry also produces $\text{HCHO}$ from vehicle exhaust in the same air basin.
2. **Columnar vs. Surface Disconnect:** TROPOMI measures the full tropospheric vertical column ($\text{mol/m}^2$). An elevated $\text{HCHO}$ column aloft does not guarantee high ground-level human breathing exposure if plumes are elevated above the nocturnal boundary layer.
"""

# -------------------------------------------------------------
# 10_Integrated_System_Architecture.md
# -------------------------------------------------------------
doc_10 = r"""# VayuDrishti: Integrated System Architecture

**Document Identifier:** `reports/10_Integrated_System_Architecture.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `dashboard/app.py`, `src/models/predict.py`, `src/features/feature_store.py`, `src/hcho/`  

---

## 1. System Philosophy: Unified Interface, Decoupled Analytics

The core architectural principle of VayuDrishti is **strict analytical decoupling behind a unified intelligence presentation**:

```mermaid
graph TD
    subgraph "Data Storage Layer (Apache Parquet & Joblib)"
        D1["data/processed/station_hourly_feature_store.parquet (204k rows)"]
        D2["data/processed/spatial_aqi_predictions.parquet (104k rows)"]
        D3["data/processed/hcho/hcho_seasonal_grid.parquet (104k rows)"]
        D4["data/processed/hcho/hcho_hotspot_clusters.parquet (29 rows)"]
        D5["data/processed/hcho/frp_lag_analysis.parquet (16 rows)"]
        D6["data/processed/hcho/hcho_backward_trajectories.parquet (51 rows)"]
        M1["models/champion_pm25_model.joblib"]
        M2["models/pm10_model.joblib"]
        M3["models/spatial_pm25_model.joblib"]
    end

    subgraph "Analytical Services Layer"
        P1["AQIPredictor Service (src/models/predict.py)"]
        P2["Spatial Grid Inferencer"]
        P3["Atmospheric What-If Simulator"]
        P4["HCHO Intelligence Suite (src/hcho/)"]
    end

    subgraph "Presentation Layer (Streamlit Dashboard)"
        UI1["1. National Overview & Live Gauges"]
        UI2["2. India-Wide Spatial AQI Heatmap (26k Cells)"]
        UI3["3. Multi-Horizon Station Forecasting (1h & 6h)"]
        UI4["4. CPCB Station Network Health Diagnostic"]
        UI5["5. Atmospheric What-If Policy Simulator"]
        UI6["6. Spatial Uncertainty & Disagreement Explorer"]
        UI7["7. Comparative Model Performance Benchmarks"]
        UI8["8. Satellite HCHO Hotspot & Source Intelligence"]
    end

    D1 --> P1
    M1 --> P1
    M2 --> P1
    D2 --> P2
    M3 --> P2
    P1 --> P3
    D3 --> P4
    D4 --> P4
    D5 --> P4
    D6 --> P4

    P1 --> UI1
    P2 --> UI2
    P1 --> UI3
    D1 --> UI4
    P3 --> UI5
    P2 --> UI6
    D1 --> UI7
    P4 --> UI8
```

---

## 2. Directory and Repository Layout

The codebase is organized in accordance with modern Python production standards:

```
India_AQI_Prediction/
├── dashboard/
│   └── app.py                      # Production Streamlit Web Dashboard (8 Modules)
├── data/
│   ├── processed/                  # Verified feature stores and prediction matrices
│   │   ├── hcho/                   # Preprocessed TROPOMI HCHO products and clusters
│   │   ├── official_aqi_labels.parquet
│   │   ├── spatial_aqi_predictions.parquet
│   │   ├── spatial_grid_daily_features.parquet
│   │   └── station_hourly_feature_store.parquet
│   └── raw/                        # Ingested ground truth, ERA5, and AOD files
├── experiments/                    # Phase 7 comparative modeling artifacts & logs
├── models/                         # Serialized Scikit-learn, XGBoost, and Scaler models
├── notebooks/                      # 5 Verified, fully executed Jupyter Notebooks
├── reports/                        # Complete technical documentation suite
├── src/
│   ├── data_collection/            # CPCB collector, parser, and normalization
│   ├── features/                   # Feature engineering, KD-Tree crosswalk
│   ├── hcho/                       # HCHO pipeline (DOAS, Z-Score, DBSCAN, FRP)
│   └── models/                     # Training, inference, and serving classes
└── tests/                          # 36 Automated Pytest unit & integration tests
```

---

## 3. High-Performance In-Memory Caching Architecture

To deliver sub-second response times on complex spatial datasets (104,004 rows and 26,001-cell polygons), `dashboard/app.py` leverages Streamlit's two-tier caching decorators:

1. **Resource Caching (`@st.cache_resource`):**
   - Serialized machine learning models (`joblib.load`) and prediction engines (`AQIPredictor()`) are instantiated **once** upon server boot and shared across all user sessions, eliminating redundant model deserialization overhead.
2. **Data Caching (`@st.cache_data`):**
   - Heavy Parquet files are read into Arrow tables and cached in memory. Data transforms, seasonal filtering, and category mapping execute instantly without triggering disk I/O.
"""

write_doc("reports/06_Uncertainty_and_Model_Explainability.md", doc_06)
write_doc("reports/07_HCHO_Data_Collection_and_Preprocessing.md", doc_07)
write_doc("reports/08_HCHO_Anomaly_and_Hotspot_Identification.md", doc_08)
write_doc("reports/09_HCHO_Source_Analysis.md", doc_09)
write_doc("reports/10_Integrated_System_Architecture.md", doc_10)
