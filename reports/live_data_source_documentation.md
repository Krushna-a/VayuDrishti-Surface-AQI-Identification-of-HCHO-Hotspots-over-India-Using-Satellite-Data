# VayuDrishti: Live CPCB Data Source Documentation

**Document Identifier:** `reports/live_data_source_documentation.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Primary Endpoint:** Government of India Open Government Data (data.gov.in) CAAQMS Real-Time API  
**Catalog Resource ID:** `3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69`  

---

## 1. Upstream Authority and Access Specifications

The Central Pollution Control Board (CPCB) operates the National Air Quality Monitoring Programme (NAMP) and Continuous Ambient Air Quality Monitoring Stations (CAAQMS) across India. Under the National Data Sharing and Accessibility Policy (NDSAP), real-time hourly telemetry is published via the Open Government Data (OGD) Platform India (`data.gov.in`).

### API Endpoint Specification
- **Base URL:** `https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69`
- **Catalog Title:** "Real time Air Quality Index from various locations"
- **Data Publisher:** Central Pollution Control Board (CPCB), Ministry of Environment, Forest and Climate Change.
- **Protocol:** HTTPS GET with TLS 1.2+
- **Format:** JSON (`format=json`)
- **Authentication:** Mandatory API Key (`api-key=<KEY>`).
- **Configuration in VayuDrishti:** Sourced from environment variable `DATA_GOV_IN_API_KEY` with automatic fallback to pre-verified research key.

---

## 2. API Query Parameters and Payload Structure

| Parameter | Type | Required | Description & Usage |
| :--- | :--- | :--- | :--- |
| `api-key` | String | Yes | Valid 56-character data.gov.in API key |
| `format` | String | Yes | Set to `json` |
| `filters[city]` | String | Optional | Case-sensitive Indian city name (e.g. `Delhi`, `Bengaluru`, `Lucknow`) |
| `filters[station]` | String | Optional | Exact CPCB station name (e.g. `Anand Vihar, Delhi - DPCC`) |
| `limit` | Integer | Optional | Number of pollutant records to return (default: 10) |
| `offset` | Integer | Optional | Record pagination offset index |

### Sample JSON Response Snippet
```json
{
  "index_name": "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69",
  "title": "Real time Air Quality Index from various locations",
  "total": 7,
  "count": 7,
  "records": [
    {
      "country": "India",
      "state": "Delhi",
      "city": "Delhi",
      "station": "Anand Vihar, Delhi - DPCC",
      "last_update": "17-11-2026 09:00:00",
      "latitude": "28.647622",
      "longitude": "77.315809",
      "pollutant_id": "PM2.5",
      "min_value": "87",
      "max_value": "356",
      "avg_value": "210"
    }
  ]
}
```

---

## 3. Data Cleaning, Validation and Anomaly Rules

Incoming real-time telemetry undergoes strict programmatic verification before rendering:

1. **Timezone Conversion:**
   The `last_update` string (`DD-MM-YYYY HH:MM:SS`) is parsed and assigned the `Asia/Kolkata` (`UTC+05:30`) timezone.
2. **Freshness Assessment:**
   $$\Delta t = t_{\text{now, IST}} - t_{\text{update, IST}}$$
   - $\Delta t \le 120\text{ min} \implies$ **Live (< 2 hours)** (`#10b981`)
   - $120 < \Delta t \le 360\text{ min} \implies$ **Recent (2–6 hours)** (`#3b82f6`)
   - $360 < \Delta t \le 1440\text{ min} \implies$ **Delayed (6–24 hours)** (`#f59e0b`)
   - $\Delta t > 1440\text{ min} \implies$ **Stale (> 24 hours)** (`#ef4444`)
3. **Physical Plausibility Filtering:**
   Outlier sensor glitches are rejected if outside physical atmospheric bounds:
   - $\text{PM}_{2.5} \in [0.0, 999.0]\ \mu\text{g/m}^3$
   - $\text{PM}_{10} \in [0.0, 1500.0]\ \mu\text{g/m}^3$
   - $\text{NO}_2, \text{SO}_2, \text{O}_3 \in [0.0, 500.0]\ \mu\text{g/m}^3$
   - $\text{CO} \in [0.0, 100.0]\ \text{mg/m}^3$
   - $\text{NH}_3 \in [0.0, 1000.0]\ \mu\text{g/m}^3$
4. **Sensor Anomaly Detection:**
   A sensor inversion alert is triggered when:
   $$\text{PM}_{2.5} > 1.15 \times \text{PM}_{10} \quad \text{and} \quad \text{PM}_{2.5} > 30.0\ \mu\text{g/m}^3$$
   This alerts users to either a localized secondary condensation event or an uncalibrated optical particle counter.

---

## 4. Failure Handling and Offline Guardrails

When running in sandbox environments or during upstream server maintenance:
- If HTTP response status is not 200 or connection times out after 15 seconds, the collector captures the exception and returns `status="unavailable"`.
- The dashboard immediately renders:
  > **Live CPCB data currently unavailable.**
- **Zero Fabrication:** Under no circumstances does VayuDrishti simulate or fabricate fake current readings.
