#!/usr/bin/env python3
"""One-off consolidation (28 Nov 2026): remove duplicate pages that competed for the same searches.
Retired pages become redirect stubs (meta refresh 0 + canonical + JS) to the page that stays,
and every internal link is rewritten to point straight at the kept page."""
import os, re, glob, shutil
ROOT = os.path.expanduser('~/vscode-code')
S = 'https://nxtcraft.github.io'
REPOS = [d for d in os.listdir(ROOT) if os.path.isdir(f'{ROOT}/{d}/.git') and d not in ('india-trading', 'upstox-auth', 'faceless-youtube')]

def stub(rel_file, target, title):
    u = S + target
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Moved: {title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{u}">
<meta http-equiv="refresh" content="0; url={u}">
<script>location.replace("{u}"+location.hash)</script>
</head><body style="font:16px/1.6 system-ui,sans-serif;padding:40px 16px;text-align:center">
<p>This page has moved to <a href="{u}">{title}</a>.</p>
</body></html>
'''
    f = f'{ROOT}/{rel_file}'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(html)

# 1. /pdf-tools/ -> /documents/ (section page renamed; PDF tools themselves live at /pdflab/)
hub = f'{ROOT}/nxtcraft.github.io'
src = open(f'{hub}/pdf-tools/index.html').read()
if 'http-equiv="refresh"' not in src:
    d = src.replace(f'{S}/pdf-tools/', f'{S}/documents/')
    d = re.sub(r'<title>.*?</title>', '<title>Document Tools India — PDF, Exam Photo, Aadhaar Mask, Resume | NxtCraft</title>', d, count=1, flags=re.S)
    newdesc = 'Free document tools for India: PDF tools, exam photo and signature resizer, passport photo, Aadhaar masking, resume and marriage biodata maker. Files stay on your device.'
    d = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + newdesc, d, count=1)
    d = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + newdesc, d, count=1)
    d = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>Document Tools India — PDF, Photo, Aadhaar, Resume', d, count=1)
    d = d.replace('<h1>📄 Free PDF Tools</h1>', '<h1>📄 Document Tools</h1>')
    d = d.replace('Merge, Compress, Convert, Protect — All client-side, files stay on your device', 'PDFs, exam photos, Aadhaar, resumes and biodata — all in your browser, files stay on your device')
    d = d.replace('/ PDF Tools</div>', '/ Documents</div>').replace('Why Use NxtCraft PDF Tools Instead of iLovePDF or SmallPDF?', 'Why Use NxtCraft Document Tools Instead of Upload-Based Sites?')
    os.makedirs(f'{hub}/documents', exist_ok=True); open(f'{hub}/documents/index.html', 'w').write(d)
    stub('nxtcraft.github.io/pdf-tools/index.html', '/documents/', 'Document Tools')

# 2. other retired pages
RETIRE = {
    'nxtcraft.github.io/dev-tools/index.html': ('/devlab/', 'DevLab — Developer Tools'),
    'tradecalc/sip/index.html': ('/sipcalc/', 'SIP Calculator'),
    'invoicekit/guide/index.html': ('/invoicelab/gst-invoice-guide/', 'How to Create a GST Invoice'),
    'pdfcraft/guide/index.html': ('/pdflab/guides/', 'PDF How-to Guides'),
    'pdfcraft/guides/compress-pdf-to-100kb-200kb-1mb/index.html': ('/pdflab/compress/', 'Compress PDF'),
    'minitools/index.html': ('/', 'NxtCraft Free Tools'),
    'yantra/pdf/index.html': ('/documents/', 'Document Tools'), 'yantra/docs/index.html': ('/documents/', 'Document Tools'),
    'yantra/image/index.html': ('/documents/', 'Document Tools'), 'yantra/dev/index.html': ('/devlab/', 'DevLab — Developer Tools'),
}
for f, (t, title) in RETIRE.items(): stub(f, t, title)
for f in ('minitools/about.html', 'minitools/privacy.html', 'minitools/contact.html'): pass  # already stubs to hub pages

# 3. rewrite internal links everywhere (skip stub files)
ABS = [('/pdf-tools/', '/documents/'), ('/dev-tools/', '/devlab/'), ('/tradecalc/sip/', '/sipcalc/'),
       ('/invoicelab/guide/', '/invoicelab/gst-invoice-guide/'), ('/pdflab/guide/', '/pdflab/guides/'),
       ('/pdflab/guides/compress-pdf-to-100kb-200kb-1mb/', '/pdflab/compress/')]
changed = set()
for repo in REPOS:
    for f in glob.glob(f'{ROOT}/{repo}/**/*.html', recursive=True):
        if '/node_modules/' in f: continue
        s = open(f, encoding='utf8').read()
        if 'http-equiv="refresh"' in s: continue
        o = s
        for a, b in ABS:
            s = s.replace(f'{S}{a}', f'{S}{b}').replace(f'href="{a}"', f'href="{b}"')
        s = s.replace('"name":"PDF & Docs","item":"https://nxtcraft.github.io/documents/"', '"name":"Documents","item":"https://nxtcraft.github.io/documents/"')
        rel = os.path.relpath(f, ROOT)
        if rel == 'tradecalc/index.html': s = s.replace('href="sip/"', 'href="/sipcalc/"')
        if rel == 'invoicekit/index.html': s = s.replace('href="guide/"', 'href="gst-invoice-guide/"')
        if rel == 'pdfcraft/index.html': s = s.replace('href="guide/"', 'href="guides/"')
        if rel == 'pdfcraft/guides/index.html': s = s.replace('href="compress-pdf-to-100kb-200kb-1mb/"', 'href="../compress/"')
        if rel == 'nxtcraft.github.io/index.html':
            s = re.sub(r'\s*<a class="tool-card" href="minitools/".*?</a>', '', s, count=1, flags=re.S)
            s = s.replace('📄 PDF &amp; Docs →', '📄 Documents →').replace('⚙️ Dev tools →', '⚙️ DevLab →')
        if rel == 'nxtcraft.github.io/about/index.html':
            s = re.sub(r'\s*<div class="tool-item"><strong><a href="https://nxtcraft\.github\.io/minitools/".*?</div>', '', s, count=1, flags=re.S)
        if rel.startswith('huelab/') and rel.endswith('index.html') and '/guide/' not in rel:
            s = s.replace('Free Color Palette Generator &amp; Contrast Checker | HueLab', 'Free Color Palette Generator — Pick, Mix &amp; Export Colors | HueLab')
        if s != o: open(f, 'w', encoding='utf8').write(s); changed.add(rel)

# 4. sitemaps: drop retired URLs, add /documents/
gone = ['/pdf-tools/', '/dev-tools/', '/tradecalc/sip/', '/invoicelab/guide/', '/pdflab/guide/', '/pdflab/guides/compress-pdf-to-100kb-200kb-1mb/', '/minitools/']
for sm in glob.glob(f'{ROOT}/*/sitemap.xml'):
    s = open(sm).read(); o = s
    for g in gone: s = re.sub(r'\s*<url>\s*<loc>' + re.escape(S + g) + r'</loc>.*?</url>', '', s, flags=re.S)
    if sm.endswith('nxtcraft.github.io/sitemap.xml') and f'{S}/documents/<' not in s:
        s = s.replace('</urlset>', f'  <url><loc>{S}/documents/</loc><lastmod>2026-11-28</lastmod></url>\n</urlset>')
    if s != o: open(sm, 'w').write(s); changed.add(os.path.relpath(sm, ROOT))
print('files changed', len(changed))
