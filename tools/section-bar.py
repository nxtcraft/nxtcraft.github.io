#!/usr/bin/env python3
# Usage: python3 nxtcraft.github.io/tools/section-bar.py  (idempotent; run after generating any new page)
"""Organise NxtCraft into Finance and PDF & Docs sections.
1) section bar after <body> on every page of each section repo (idempotent, marker nc-sec)
2) BreadcrumbList: Home > Section > ... on every page
3) rebuild tool grids on /finance/ and /pdf-tools/
"""
import re, json, glob, os, sys
ROOT = os.path.expanduser('~/vscode-code')
SITE = 'https://nxtcraft.github.io/'
SERVE = {'invoicekit': 'invoicelab', 'pdfcraft': 'pdflab', 'imagecraft': 'imglab',
         'resumekit': 'resumeforge', 'qrcraft': 'qrlab'}
SECTIONS = {
  'finance': dict(name='Finance', path='finance/', label='Finance tools',
    repos='taxcalc gratuity pfcalc emicalc sipcalc fdcalc gstcalc tradecalc salaryslip rentreceipt invoicekit shopbook'.split(),
    links=[('Income Tax','taxcalc/'),('Tax by Salary','taxcalc/salary/'),('Old vs New','taxcalc/regime/'),('HRA','taxcalc/hra/'),
           ('In-hand Salary','taxcalc/take-home/'),('Gratuity','gratuity/'),('FnF','gratuity/fnf/'),('PF &amp; PPF','pfcalc/'),
           ('EMI','emicalc/'),('SIP','sipcalc/'),('FD &amp; RD','fdcalc/'),('GST','gstcalc/'),('Salary Slip','salaryslip/'),
           ('Rent Receipt','rentreceipt/'),('Invoice','invoicelab/'),('Trading','tradecalc/'),('ShopBook','shopbook/')]),
  'docs': dict(name='Documents', path='documents/', label='Document tools',
    repos='pdfcraft imagecraft aadhaar-mask pdf-text resumekit biodatakit qrcraft'.split(),
    links=[('PDF Tools','pdflab/'),('Compress PDF','pdflab/compress/'),('Merge PDF','pdflab/merge/'),('Unlock PDF','pdflab/unlock/'),
           ('Edit PDF','pdflab/edit/'),('PDF to Word','pdflab/pdf-to-word/'),('Image Tools','imglab/'),('Exam Photo','imglab/exam/'),
           ('Passport Photo','imglab/passport/'),('Aadhaar Mask','aadhaar-mask/'),('PDF to Text','pdf-text/'),
           ('Resume','resumeforge/'),('Biodata','biodatakit/'),('QR Code','qrlab/')]),
}
CSS = ('.nc-sec{background:#f1f5f9;border-bottom:1px solid #e2e8f0;font:500 12.5px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;'
       'display:flex;align-items:center;gap:12px;padding:0 14px;min-height:34px;overflow-x:auto;white-space:nowrap;'
       'scrollbar-width:none;position:relative;z-index:30;box-sizing:border-box;margin:0;text-align:left}'
       '.nc-sec::-webkit-scrollbar{display:none}.nc-sec a{color:#334155!important;text-decoration:none!important;padding:8px 0;background:none!important}'
       '.nc-sec a:hover{color:#4f46e5!important}.nc-sec .nc-b{font-weight:700;color:#0f172a!important}'
       '.nc-sec .nc-s{color:#94a3b8}.nc-sec a[aria-current="page"]{color:#4f46e5!important;font-weight:700;box-shadow:inset 0 -2px #4f46e5}'
       '@media print{.nc-sec{display:none!important}}')

def bar(key, url_path):
    s = SECTIONS[key]
    cur = max((p for _, p in s['links'] if url_path.startswith(p)), key=len, default=None)
    items = ''.join(f'<a href="{SITE}{p}"{" aria-current=\"page\"" if p == cur else ""}>{t}</a>' for t, p in s['links'])
    return (f'<!-- nc-sec --><div class="nc-sec" role="navigation" aria-label="{s["label"]}"><style>{CSS}</style>'
            f'<a class="nc-b" href="{SITE}">NxtCraft</a><span class="nc-s">›</span>'
            f'<a class="nc-b" href="{SITE}{s["path"]}"{" aria-current=\"page\"" if cur is None and url_path == s["path"] else ""}>{s["name"]}</a>'
            f'<span class="nc-s">|</span>{items}</div><!-- /nc-sec -->')

def walk(o):
    if isinstance(o, dict):
        if o.get('@type') == 'BreadcrumbList': yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)

def fix_crumbs(s, key):
    sec = SECTIONS[key]; secname = sec['name'].replace('&amp;', '&'); securl = SITE + sec['path']
    def rep(m):
        try: j = json.loads(m.group(2))
        except Exception: return m.group(0)
        changed = False
        for b in walk(j):
            el = b['itemListElement']
            if any(i.get('item') == securl for i in el): continue
            if not el or el[0].get('item') != SITE: continue
            el.insert(1, {'@type': 'ListItem', 'position': 2, 'name': secname, 'item': securl})
            for n, i in enumerate(el, 1): i['position'] = n
            changed = True
        return m.group(1) + json.dumps(j, ensure_ascii=False, separators=(',', ':')) + m.group(3) if changed else m.group(0)
    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', rep, s, flags=re.S)

def inject(s, html):
    s = re.sub(r'<!-- nc-sec -->.*?<!-- /nc-sec -->', '', s, flags=re.S)
    h = s.find('</head>')
    m = re.compile(r'<body[^>]*>', re.I).search(s, h if h >= 0 else 0)
    if not m: return None
    return s[:m.end()] + html + s[m.end():]

def main():
    done = 0
    for key, sec in SECTIONS.items():
        for repo in sec['repos']:
            base = os.path.join(ROOT, repo)
            for f in glob.glob(base + '/**/*.html', recursive=True):
                if '/node_modules/' in f or os.path.basename(f).startswith('google'): continue
                s = open(f, encoding='utf8').read()
                if 'http-equiv="refresh"' in s.lower(): continue
                if '<!-- nc-embed -->' in s: continue  # embeddable widgets: no site chrome
                rel = os.path.relpath(os.path.dirname(f), base).replace('\\', '/')
                url_path = SERVE.get(repo, repo) + '/' + ('' if rel == '.' else rel + '/')
                if not f.endswith('index.html'): url_path += os.path.basename(f)
                n = inject(s, bar(key, url_path))
                if n is None: print('NOBODY', f); continue
                n = fix_crumbs(n, key)
                if n != s: open(f, 'w', encoding='utf8').write(n); done += 1
    print('pages updated', done)

if __name__ == '__main__': main()
