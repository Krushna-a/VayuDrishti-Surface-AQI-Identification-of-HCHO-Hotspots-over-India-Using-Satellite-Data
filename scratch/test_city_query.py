import urllib.request, ssl, json, urllib.parse

base_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'
api_key = '579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b'

def query_city(city_name):
    params = {
        'api-key': api_key,
        'format': 'json',
        'limit': 100,
        'filters[city]': city_name
    }
    query_str = urllib.parse.urlencode(params)
    url = f"{base_url}?{query_str}"
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        return json.loads(r.read().decode('utf-8'))

for test_city in ['Delhi', 'Bengaluru', 'Mumbai', 'Lucknow']:
    res = query_city(test_city)
    records = res.get('records', [])
    print(f"City '{test_city}': {len(records)} pollutant records found. Total in city: {res.get('total')}")
    stations = set(r.get('station') for r in records)
    print(f"  Stations ({len(stations)}): {list(stations)[:3]}")
    if records:
        print(f"  Last update sample: {records[0].get('last_update')}")
        pollutants = {r.get('pollutant_id'): r.get('avg_value') for r in records if r.get('station') == list(stations)[0]}
        print(f"  Pollutants for first station: {pollutants}")
