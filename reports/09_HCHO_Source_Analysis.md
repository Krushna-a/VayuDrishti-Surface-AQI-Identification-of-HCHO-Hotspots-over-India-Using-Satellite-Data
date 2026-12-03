# VayuDrishti: HCHO Potential Source Analysis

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
