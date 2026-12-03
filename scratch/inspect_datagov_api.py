import urllib.request, ssl, json

api_url = 'https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69?api-key=579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b&format=json&limit=25'
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
    data = json.loads(r.read().decode('utf-8'))

print('Top level keys:', list(data.keys()))
print('Title:', data.get('title'))
print('Total records available:', data.get('total'))
print('Count returned:', data.get('count'))
print('Created date / updated date in metadata:', data.get('created_date'), data.get('updated_date'))
records = data.get('records', [])
print(f'Number of records: {len(records)}')
if records:
    print('Sample record keys:', list(records[0].keys()))
    print('First 3 records:')
    for rec in records[:3]:
        print(rec)
