import urllib.request, ssl, re

url = 'https://app.cpcbccr.com/_next/static/chunks/app/(site)/AQIIndia/page-792160d59fe5bcf9.js?dpl=dpl_6fX8Lyh8GJ6cTGD26YF6AJ5LCk9M'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
        js = response.read().decode('utf-8', errors='ignore')

    print(f'JS length: {len(js)}')
    # Find any fetch, api, axios, or url strings
    matches = re.findall(r'["\'](/api/[^"\']+|https?://[^"\']+|/[a-zA-Z0-9_\-]+/fetch[^"\']*)["\']', js)
    print('Matches:', set(matches))
    # Also find any keywords like caaqms, aqi, ccr, station, city, state
    endpoints = re.findall(r'["\']([a-zA-Z0-9_\-/]+\.(?:php|json|aspx|action)|/api/[a-zA-Z0-9_\-/]+)["\']', js)
    print('Endpoints:', set(endpoints))
except Exception as e:
    print('Error:', e)
