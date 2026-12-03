import urllib.request, ssl, re, json

url = 'https://app.cpcbccr.com/AQIIndia'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
        html = response.read().decode('utf-8', errors='ignore')

    print(f'HTML length: {len(html)}')
    scripts = re.findall(r'<script[^>]*src="([^"]+)"', html)
    print('Found scripts:', scripts[:10])

    next_data = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html)
    if next_data:
        print('Found __NEXT_DATA__ of length:', len(next_data.group(1)))
        with open('scratch/cpcb_next_data.json', 'w', encoding='utf-8') as f:
            f.write(next_data.group(1))
        print('Saved scratch/cpcb_next_data.json')
    else:
        print('No __NEXT_DATA__ found')
        # Check for any api endpoints in html
        apis = re.findall(r'https?://[^\s"\'<>]+', html)
        print('Found URLs in html:', apis[:10])
except Exception as e:
    print('Error:', e)
