import urllib.request, ssl, json

base_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'
api_key = '579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b'

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Query with fields=state,city,station to see if field selection works
url = f"{base_url}?api-key={api_key}&format=json&fields=state,city,station,latitude,longitude"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        print('fields query returned count:', len(res.get('records', [])))
        print('Sample record with fields:', res.get('records', [])[0] if res.get('records') else None)
except Exception as e:
    print('Error on fields query:', e)
