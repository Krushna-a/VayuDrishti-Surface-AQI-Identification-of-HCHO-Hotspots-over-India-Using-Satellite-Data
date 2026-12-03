# VayuDrishti: HCHO Data Collection and Preprocessing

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
