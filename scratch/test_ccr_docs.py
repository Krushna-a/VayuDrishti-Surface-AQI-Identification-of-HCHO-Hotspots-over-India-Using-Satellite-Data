import urllib.request, ssl, re

url = 'https://app.cpcbccr.com/ccr_docs'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
        html = response.read().decode('utf-8', errors='ignore')
    print('ccr_docs fetched, length:', len(html))
    print('Title:', re.findall(r'<title>(.*?)</title>', html))
    links = re.findall(r'href="([^"]+)"', html)
    print('Links:', links[:15])
except Exception as e:
    print('Error on ccr_docs:', e)
