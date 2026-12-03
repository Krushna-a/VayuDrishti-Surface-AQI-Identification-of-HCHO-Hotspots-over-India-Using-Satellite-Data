# VayuDrishti: Limitations and Future Work

**Document Identifier:** `reports/15_Limitations_and_Future_Work.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  

---

## 1. Transparent Scientific Disclosures and Current Limitations

Academic rigor requires clear acknowledgment of methodological and practical constraints:

### 1.1 Two-Pollutant Particulate Proxy vs. Full National AQI
- **Limitation:** The official CPCB National Air Quality Index specifies monitoring up to 8 criteria pollutants ($\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, $\text{O}_3$, $\text{NH}_3$, $\text{Pb}$) with a minimum of 3 pollutants required.
- **Project Scope:** VayuDrishti implements a **2-pollutant particulate proxy** ($AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$). While particulate matter drives $>92\%$ of Indian pollution episodes, localized summer photochemical smog dominated by ground-level ozone ($\text{O}_3$) in specific traffic corridors is not captured by this proxy.

### 1.2 Columnar Satellite HCHO vs. Ground Breathing Exposure
- **Limitation:** TROPOMI measures vertically integrated tropospheric column density ($\mu\text{mol/m}^2$).
- **Implication:** An elevated satellite $\text{HCHO}$ column aloft (e.g., an elevated biomass smoke plume at $2000\text{ m}$ altitude) does not guarantee dangerous surface breathing concentrations for humans if strong thermal stratification prevents vertical mixing to the ground.

### 1.3 Offline Historical Archive Replay
- **Limitation:** To guarantee $100\%$ uptime and reproducible demonstration during academic defense, the web platform operates on a curated historical replay archive (January 2024 to early 2026) rather than an unstable live CPCB scraping connection.

### 1.4 Benchmark Network vs. Full National Coverage
- **Limitation:** Hourly autoregressive forecasting is trained and verified on 13 geographically distributed benchmark stations. While spatial infilling covers all 26,001 cells, hourly advance warning remains active only where continuous ground monitors operate.

---

## 2. Technical Roadmap and Future Work

### 2.1 Graph Neural Networks (GNN) for Spatial-Temporal Topology
Future iterations will replace independent station models with a **Spatial-Temporal Graph Neural Network (ST-GNN)**. Stations will be modeled as graph nodes connected by time-varying edges weighted by wind velocity vectors, allowing the model to learn dynamic physical advection across city clusters natively.

### 2.2 Real-Time Edge Telemetry Ingestion
Deploying an asynchronous Apache Kafka / Redis message queue to ingest live CAAQMS telemetry streams directly from CPCB Open Data APIs, backed by automated drift detection triggers that retrain models when prediction residuals exceed $2.5\sigma$.

### 2.3 WRF-Chem Numerical Chemistry Hybridization
Fusing machine learning predictions with deterministic Chemical Transport Models (such as WRF-Chem or GEOS-Chem) via Kalman filtering to combine physical mass conservation equations with data-driven non-linear residual correction.
