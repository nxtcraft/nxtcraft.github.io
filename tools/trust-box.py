#!/usr/bin/env python3
"""Adds a 'How this works / Sources / Last reviewed' box to every finance page (E-E-A-T for YMYL pages).
Idempotent (marker <!-- nc-trust -->). Skips embeddable widgets and redirect stubs.
Usage: python3 nxtcraft.github.io/tools/trust-box.py   (re-run after generating new pages)
Update REVIEWED and the per-tool text whenever rules or rates are re-checked."""
import os, re, glob, html
ROOT = os.path.expanduser('~/vscode-code')
REVIEWED = 'November 2026'
SERVE = {'invoicekit': 'invoicelab'}
REPOS = 'taxcalc gratuity pfcalc emicalc sipcalc fdcalc gstcalc salaryslip rentreceipt invoicekit tradecalc'.split()

IT = ('Income Tax Department', 'https://www.incometax.gov.in/')
# path prefix (served) -> (how it works, [sources], reviewed-line override or None)
BOX = {
  'taxcalc/': ("Applies the FY 2026-27 rules: new-regime slabs, the ₹75,000 standard deduction (₹50,000 in the old regime), the Section 87A rebate up to ₹12 lakh of taxable income, marginal relief, surcharge and 4% cess. Budget 2026 left these unchanged. Every tax figure on NxtCraft, including the tax-by-salary pages, comes from the same tax engine.",
               [IT], None),
  'taxcalc/hra/': ("Uses the three-way HRA rule: the least of HRA received, rent paid minus 10% of basic salary, and 50% (eight metro cities) or 40% of basic salary. HRA exemption is available only in the old regime.",
                   [IT], None),
  'taxcalc/capital-gains/': ("Applies the capital gains rates for shares, equity mutual funds and property, including the annual exemption on long-term equity gains, for FY 2026-27.",
                             [IT], None),
  'taxcalc/advance-tax/': ("Splits your estimated tax into the instalments due by 15 June, 15 September, 15 December and 15 March, and estimates interest for late payment.",
                           [IT], None),
  'taxcalc/nps/': ("Calculates tax saved through NPS: your own contribution under Section 80CCD(1B) (old regime) and your employer's contribution under Section 80CCD(2) (both regimes).",
                   [IT], None),
  'taxcalc/prof-tax/': ("Shows professional tax by state from each state's published slabs.",
                        [IT], "State slabs shown are for FY 2025-26 and have not yet been re-checked for FY 2026-27. Check your state's latest notification before relying on them."),
  'taxcalc/budget-2027/': ("Uses today's FY 2026-27 rules from the same tax engine; it will show the Budget 2027 changes once they are announced.",
                           [IT], None),
  'gratuity/': ("Uses the gratuity formula last basic + DA × 15 ÷ 26 × years of service, the 5-year rule for permanent staff, pro-rata gratuity after 1 year for fixed-term employees under the Labour Codes in force from 21 November 2025, and the ₹20 lakh tax-free limit.",
                [('Ministry of Labour & Employment', 'https://labour.gov.in/')], None),
  'pfcalc/': ("Projects EPF at 8.25% (FY 2025-26 rate), PPF at 7.1% and Sukanya Samriddhi at 8.2% (October–December 2026 rates). Future rates can change each quarter or year.",
              [('EPFO', 'https://www.epfindia.gov.in/'), ('National Savings Institute (small savings rates)', 'https://www.nsiindia.gov.in/')], None),
  'emicalc/': ("Uses the standard reducing-balance EMI formula: EMI = P × r × (1+r)^n ÷ ((1+r)^n − 1). Interest rates shown are examples; your lender's rate, fees and rounding may differ slightly.",
               [('Reserve Bank of India', 'https://www.rbi.org.in/')], None),
  'sipcalc/': ("Uses the future-value formula for monthly investments made at the start of each month, compounded monthly. Returns are assumptions, not guarantees; tax figures use the long-term capital gains rules for equity funds.",
               [('SEBI', 'https://www.sebi.gov.in/'), IT], None),
  'fdcalc/': ("Uses compound interest with the compounding frequency you choose (quarterly is common for bank FDs). Rates differ by bank and change often; check your bank's current rate.",
              [('Reserve Bank of India', 'https://www.rbi.org.in/')], None),
  'gstcalc/': ("Adds or removes GST at the rate you choose and splits it into CGST and SGST (within a state) or IGST (between states), using the GST rate structure in force from 22 September 2025.",
               [('GST Council', 'https://gstcouncil.gov.in/'), ('CBIC', 'https://www.cbic.gov.in/')], None),
  'salaryslip/': ("Builds a payslip from the earnings and deductions you enter. It does not calculate tax or PF for you; check figures against your payroll records.",
                  [IT, ('EPFO', 'https://www.epfindia.gov.in/')], None),
  'rentreceipt/': ("Creates rent receipts for HRA claims from the details you enter. Landlord PAN is generally needed when annual rent exceeds ₹1 lakh.",
                   [IT], None),
  'invoicelab/': ("Builds a GST invoice from the details you enter, with CGST/SGST or IGST based on the place of supply.",
                  [('GST Council', 'https://gstcouncil.gov.in/'), ('CBIC', 'https://www.cbic.gov.in/')], None),
  'tradecalc/': ("Calculates position size, risk-reward, profit and loss and charges from the figures you enter. Brokerage and exchange charges vary by broker; check your broker's current charges.",
                 [('SEBI', 'https://www.sebi.gov.in/'), ('NSE', 'https://www.nseindia.com/')], None),
}
CSS = ('.nc-trust{max-width:820px;margin:28px auto 8px;padding:14px 16px;border:1px solid rgba(127,127,127,.35);border-radius:12px;'
       'font:14px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif;color:inherit;text-align:left;box-sizing:border-box}'
       '.nc-trust h2{font-size:1rem;margin:0 0 6px}.nc-trust p{margin:0 0 6px}.nc-trust a{color:inherit;text-decoration:underline}'
       '.nc-trust .m{opacity:.8;font-size:13px}@media print{.nc-trust{display:none}}')

def box(path):
    key = max((k for k in BOX if path.startswith(k)), key=len)
    how, srcs, override = BOX[key]
    src = ' · '.join(f'<a href="{u}" target="_blank" rel="noopener nofollow">{html.escape(n)}</a>' for n, u in srcs)
    reviewed = override or f'Rules and rates last reviewed: {REVIEWED}, for FY 2026-27.'
    return (f'<!-- nc-trust --><section class="nc-trust" aria-label="How this calculator works"><style>{CSS}</style>'
            f'<h2>How this works</h2><p>{html.escape(how)}</p>'
            f'<p><strong>Official sources:</strong> {src}</p>'
            f'<p class="m">{html.escape(reviewed)} Results are estimates for guidance, not tax or financial advice. '
            f'Spotted an error or an outdated rate? Email <a href="mailto:nxtcraft.tools@gmail.com">nxtcraft.tools@gmail.com</a> and we will check it against the official source.</p>'
            f'</section><!-- /nc-trust -->')

n = 0
for repo in REPOS:
    base = f'{ROOT}/{repo}'
    for f in glob.glob(base + '/**/index.html', recursive=True):
        if '/node_modules/' in f or '/embed/' in f or '/tools/' in f: continue
        s = open(f, encoding='utf8').read()
        if 'http-equiv="refresh"' in s or '<!-- nc-embed -->' in s: continue
        rel = os.path.relpath(os.path.dirname(f), base).replace('\\', '/')
        path = SERVE.get(repo, repo) + '/' + ('' if rel == '.' else rel + '/')
        b = box(path)
        o = s; s = re.sub(r'<!-- nc-trust -->.*?<!-- /nc-trust -->', '', s, flags=re.S)
        for anchor in ('<nav class="nc-legal"', '<footer', '</body>'):
            i = s.rfind(anchor) if anchor != '<nav class="nc-legal"' else s.find(anchor)
            if i > 0: s = s[:i] + b + s[i:]; break
        if s != o: open(f, 'w', encoding='utf8').write(s); n += 1
print('pages with trust box updated', n)
