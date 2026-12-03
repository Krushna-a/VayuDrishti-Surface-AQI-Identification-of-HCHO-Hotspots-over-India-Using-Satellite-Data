import urllib.request, ssl, json, urllib.parse

base_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'
api_key = '579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b'

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Test limit parameter
for limit_val in [10, 50, 100, 500]:
    url = f"{base_url}?api-key={api_key}&format=json&limit={limit_val}&filters%5Bcity%5D=Delhi"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        print(f"limit={limit_val} -> returned count: {len(res.get('records', []))}, total: {res.get('total')}")
