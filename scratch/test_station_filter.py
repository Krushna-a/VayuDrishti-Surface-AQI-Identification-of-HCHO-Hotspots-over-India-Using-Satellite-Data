import urllib.request, ssl, json, urllib.parse

base_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'
api_key = '579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b'

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Test offset and station filter
station_name = "Anand Vihar, Delhi - DPCC"
url = f"{base_url}?api-key={api_key}&format=json&filters%5Bcity%5D=Delhi&filters%5Bstation%5D={urllib.parse.quote(station_name)}"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
    res = json.loads(r.read().decode('utf-8'))
    print(f"Station '{station_name}': total {res.get('total')}, returned {len(res.get('records', []))}")
    for rec in res.get('records', []):
        print(f"  {rec.get('pollutant_id')}: min={rec.get('min_value')}, max={rec.get('max_value')}, avg={rec.get('avg_value')}, update={rec.get('last_update')}")
