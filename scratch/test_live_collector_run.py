import os, sys
sys.path.append(os.path.abspath("."))

from src.data_collection.live_cpcb_collector import LiveCPCBCollector

collector = LiveCPCBCollector()
res = collector.fetch_city_stations_live("Delhi")
print("Delhi res:", res.get("status"), res.get("error"))

st_res = collector.fetch_station_live("Anand Vihar, Delhi - DPCC", "Delhi")
print("Station res:", st_res.get("status"), st_res.get("error"))
