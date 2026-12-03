# VayuDrishti: HCHO Anomaly and Hotspot Identification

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
