#!/usr/bin/env python3
"""Submit every URL in sitemap.xml (or URLs given as arguments) to IndexNow (Bing, Yandex, Seznam, Naver...).
Key file: https://nxtcraft.github.io/36b982361ec8ee027931305bb115e1d5.txt
Usage: python3 nxtcraft.github.io/tools/indexnow.py            # whole sitemap
       python3 nxtcraft.github.io/tools/indexnow.py URL [URL..] # just these (e.g. after publishing new pages)
Also regenerate sitemap.txt from sitemap.xml before pushing:  python3 nxtcraft.github.io/tools/indexnow.py --txt"""
import json, os, re, sys, urllib.request
HOST = 'nxtcraft.github.io'; KEY = '36b982361ec8ee027931305bb115e1d5'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(HERE, 'sitemap.xml')).read())
if sys.argv[1:] == ['--txt']:
    open(os.path.join(HERE, 'sitemap.txt'), 'w').write('\n'.join(urls) + '\n'); print('sitemap.txt', len(urls)); sys.exit()
if sys.argv[1:]: urls = sys.argv[1:]
body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    with urllib.request.urlopen(req, timeout=30) as r: print('IndexNow', r.status, len(urls), 'URLs')
except urllib.error.HTTPError as e: print('IndexNow HTTP', e.code, e.read()[:300])
