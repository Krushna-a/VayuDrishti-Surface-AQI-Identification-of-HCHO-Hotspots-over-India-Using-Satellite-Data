import urllib.request, ssl, re

url = 'https://app.cpcbccr.com/AQIIndia'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
    html = response.read().decode('utf-8', errors='ignore')

# Save html for inspection
with open('scratch/cpcb_page.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Saved scratch/cpcb_page.html')

scripts = re.findall(r'src="(/_next/static/chunks/[^"]+)"', html)
for s in scripts:
    s_url = 'https://app.cpcbccr.com' + s
    try:
        with urllib.request.urlopen(urllib.request.Request(s_url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=10, context=ctx) as r:
            js = r.read().decode('utf-8', errors='ignore')
            # Look for api calls or fetch or https
            api_calls = re.findall(r'["\'](https?://[^"\']+|/api/[^"\']+)["\']', js)
            filtered = [a for a in api_calls if not a.endswith('.js') and not a.endswith('.svg') and not a.endswith('.png') and 'w3.org' not in a]
            if filtered:
                print(f'{s} ({len(js)} bytes) -> {set(filtered[:8])}')
    except Exception as e:
        print(f'{s} -> {e}')
