import os, sys
sys.path.append(os.path.abspath("."))

from src.data_collection.live_cpcb_collector import LiveCPCBCollector

collector = LiveCPCBCollector()
cities = collector.get_available_cities()
print(f"Total available cities from metadata: {len(cities)}")
print(f"First 10 cities: {cities[:10]}")

delhi_stations = collector.get_stations_for_city("Delhi")
print(f"\nStations in Delhi: {len(delhi_stations)}")
print(f"Sample station: {delhi_stations[0] if delhi_stations else None}")

# Fetch live station data for Anand Vihar
res = collector.fetch_station_live("Anand Vihar, Delhi - DPCC", "Delhi")
print("\n--- Anand Vihar Live Result ---")
print(f"Status: {res.get('status')}")
print(f"Calculated AQI: {res.get('calculated_aqi')} ({res.get('aqi_category')})")
print(f"AQI Type: {res.get('aqi_type')}")
print(f"Governing Pollutant: {res.get('governing_pollutant')}")
print(f"Last Update Formatted: {res.get('last_update_formatted')}")
print(f"Freshness: {res.get('freshness')}")
print(f"Pollutants count: {len(res.get('pollutants', {}))}")
for p, d in res.get('pollutants', {}).items():
    print(f"  {p}: avg={d['avg']} {d['unit']}, sub_index={d['sub_index']}")
print(f"Sensor anomalies: {res.get('sensor_anomalies')}")
