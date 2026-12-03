import urllib.request, ssl, json, urllib.parse, time

base_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'
api_key = '579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b'

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Test 1: URL with raw urlencode
params = {
    'api-key': api_key,
    'format': 'json',
    'filters[city]': 'Delhi',
    'filters[station]': 'Anand Vihar, Delhi - DPCC'
}
q1 = urllib.parse.urlencode(params)
url1 = f"{base_url}?{q1}"
print("URL1:", url1)

t0 = time.time()
try:
    req = urllib.request.Request(url1, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        print(f"URL1 Success in {time.time()-t0:.2f}s! Total={res.get('total')}, returned={len(res.get('records', []))}")
except Exception as e:
    print(f"URL1 Failed in {time.time()-t0:.2f}s: {e}")
