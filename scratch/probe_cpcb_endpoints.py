import urllib.request, ssl, json

urls = [
    'https://airquality.cpcb.gov.in/ccr/',
    'https://airquality.cpcb.gov.in/ccr_api/weather_data',
    'https://airquality.cpcb.gov.in/caaqms/fetch_table_data',
    'https://airquality.cpcb.gov.in/ccr_api/get_aqi_hourly',
    'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69?api-key=579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b&format=json&limit=10',
    'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69?api-key=579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b&format=json&limit=1',
    'https://app.cpcbccr.com/caaqms/fetch_table_data',
    'https://app.cpcbccr.com/AQIIndia/get_station_data',
]

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for u in urls:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            body = r.read(500)
            print(f'SUCCESS: {u} -> Status {r.status}, length {len(body)}, snippet: {body[:150]}')
    except Exception as e:
        print(f'FAILED: {u} -> {e}')
