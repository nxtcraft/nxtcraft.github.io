import os
R=os.path.expanduser('~/vscode-code')
CSS='''*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#fff;--fg:#0f172a;--mu:#64748b;--ln:#e2e8f0;--soft:#f8fafc;--ac:%(ac)s;--acs:%(acs)s}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f172a;--fg:#e2e8f0;--mu:#94a3b8;--ln:#334155;--soft:#1e293b}}
:root[data-theme=dark]{--bg:#0f172a;--fg:#e2e8f0;--mu:#94a3b8;--ln:#334155;--soft:#1e293b}
html,body{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
.w{max-width:440px;margin:0 auto;padding:14px;border:1px solid var(--ln);border-radius:12px}
h1{font-size:15px;font-weight:700;margin-bottom:10px}h1 span{color:var(--ac)}
label{display:block;font-size:12px;color:var(--mu);margin:8px 0 3px}
input{width:100%%;padding:8px 10px;border:1px solid var(--ln);border-radius:8px;background:var(--soft);color:var(--fg);font-size:15px;font-variant-numeric:tabular-nums}
input:focus{outline:2px solid var(--ac);border-color:transparent}
.row{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.out{margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:8px}
.o{background:var(--soft);border:1px solid var(--ln);border-radius:10px;padding:8px 10px}.o.main{grid-column:1/-1;border-color:var(--ac)}
.k{font-size:11px;color:var(--mu);text-transform:uppercase;letter-spacing:.03em}.v{font-size:18px;font-weight:800;font-variant-numeric:tabular-nums}.main .v{font-size:24px;color:var(--ac)}
.note{font-size:12px;color:var(--mu);margin-top:8px}
.ft{margin-top:10px;padding-top:8px;border-top:1px solid var(--ln);display:flex;justify-content:space-between;gap:8px;font-size:12px}
.ft a{color:var(--ac);text-decoration:none;font-weight:600}'''
def page(title,ac,acs,body,js,full,extra_head=''):
    return f'''<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — embeddable widget | NxtCraft</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://nxtcraft.github.io{full}">
<script>try{{var t=new URLSearchParams(location.search).get('theme');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<style>{CSS % {'ac':ac,'acs':acs}}</style>{extra_head}
</head><body><!-- nc-embed --><div class="w">
{body}
<div class="ft"><a href="https://nxtcraft.github.io{full}" target="_blank" rel="noopener">Full calculator ↗</a><a href="https://nxtcraft.github.io/" target="_blank" rel="noopener">Free tools by NxtCraft</a></div>
</div>
<script>
var q=new URLSearchParams(location.search);function $(i){{return document.getElementById(i)}}
function n(i){{var v=parseFloat(String($(i).value).replace(/,/g,''));return isFinite(v)?v:0}}
function inr(x){{return '₹'+Math.round(x).toLocaleString('en-IN')}}
function sh(x){{return x>=1e7?'₹'+(x/1e7).toFixed(2)+' Cr':x>=1e5?'₹'+(x/1e5).toFixed(2)+' L':inr(x)}}
{js}
document.querySelectorAll('input').forEach(function(e){{var p=q.get(e.id);if(p)e.value=p;e.addEventListener('input',calc)}});calc();
</script></body></html>
'''
# --- income tax
tax_body='''<h1>Income Tax Calculator <span>FY 2026-27</span></h1>
<label for="salary">Annual salary (gross, ₹)</label><input id="salary" inputmode="numeric" value="1500000">
<label for="ded">Old-regime deductions (80C, 80D, HRA, home loan…), ₹</label><input id="ded" inputmode="numeric" value="200000">
<div class="out"><div class="o main"><div class="k" id="bk">You save more with</div><div class="v" id="best">—</div></div>
<div class="o"><div class="k">New regime tax</div><div class="v" id="nw">—</div></div><div class="o"><div class="k">Old regime tax</div><div class="v" id="od">—</div></div></div>
<p class="note">Salaried individual below 60. Includes standard deduction, 87A rebate, surcharge and 4% cess.</p>'''
tax_js='''function calc(){var g=n('salary'),d=n('ded');var a=calcNew(g,0,'2627').totalTax,b=calcOld(g,{other:d},'2627').totalTax;
$('nw').textContent=inr(a);$('od').textContent=inr(b);
$('best').textContent=a===b?'Both equal — '+inr(a):(a<b?'New regime — saves '+inr(b-a):'Old regime — saves '+inr(a-b));}'''
open(f'{R}/taxcalc/embed/index.html','w').write(page('Income Tax Calculator FY 2026-27','#d97706','#fef3c7',tax_body,tax_js,'/taxcalc/','\n<script src="../js/tax.js"></script>'))
# --- EMI
emi_body='''<h1>EMI <span>Calculator</span></h1>
<label for="amount">Loan amount (₹)</label><input id="amount" inputmode="numeric" value="3000000">
<div class="row"><div><label for="rate">Interest rate (% a year)</label><input id="rate" inputmode="decimal" value="8.5"></div><div><label for="years">Tenure (years)</label><input id="years" inputmode="decimal" value="20"></div></div>
<div class="out"><div class="o main"><div class="k">Monthly EMI</div><div class="v" id="emi">—</div></div>
<div class="o"><div class="k">Total interest</div><div class="v" id="int">—</div></div><div class="o"><div class="k">Total payment</div><div class="v" id="tot">—</div></div></div>
<p class="note">Standard reducing-balance EMI. Your lender's figure may differ slightly due to rounding and fees.</p>'''
emi_js='''function calc(){var P=n('amount'),R=n('rate'),Y=n('years'),m=Math.round(Y*12),r=R/12/100;
if(P<=0||m<=0){$('emi').textContent='—';return}var e=r>0?P*r*Math.pow(1+r,m)/(Math.pow(1+r,m)-1):P/m;
$('emi').textContent=inr(e);$('int').textContent=sh(e*m-P);$('tot').textContent=sh(e*m);}'''
open(f'{R}/emicalc/embed/index.html','w').write(page('EMI Calculator','#2563eb','#dbeafe',emi_body,emi_js,'/emicalc/'))
# --- SIP
sip_body='''<h1>SIP <span>Calculator</span></h1>
<label for="amt">Monthly SIP (₹)</label><input id="amt" inputmode="numeric" value="5000">
<div class="row"><div><label for="rate">Expected return (% a year)</label><input id="rate" inputmode="decimal" value="12"></div><div><label for="years">Period (years)</label><input id="years" inputmode="decimal" value="15"></div></div>
<div class="out"><div class="o main"><div class="k">Estimated value</div><div class="v" id="fv">—</div></div>
<div class="o"><div class="k">You invest</div><div class="v" id="inv">—</div></div><div class="o"><div class="k">Estimated gains</div><div class="v" id="gain">—</div></div></div>
<p class="note">Assumed return, compounded monthly; investing at the start of each month. Mutual fund returns are not guaranteed.</p>'''
sip_js='''function calc(){var P=n('amt'),R=n('rate'),Y=n('years'),k=Math.round(Y*12),r=R/12/100;
if(P<=0||k<=0){$('fv').textContent='—';return}var f=r>0?P*((Math.pow(1+r,k)-1)/r)*(1+r):P*k;
$('fv').textContent=sh(f);$('inv').textContent=sh(P*k);$('gain').textContent=sh(f-P*k);}'''
open(f'{R}/sipcalc/embed/index.html','w').write(page('SIP Calculator','#059669','#d1fae5',sip_body,sip_js,'/sipcalc/'))
print('widgets written')
