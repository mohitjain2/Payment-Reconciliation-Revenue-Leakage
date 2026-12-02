"""Build a self-contained HTML reconciliation dashboard from the pipeline outputs."""
import csv, os, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "..", "outputs")
OUT = os.path.join(HERE, "..", "dashboard", "Reconciliation_Dashboard.html")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---- load payments ----
gross = settled = 0.0
by_status = {}
by_method = {}
with open(os.path.join(OUTD, "payments.csv")) as f:
    for r in csv.DictReader(f):
        amt = float(r["Amount"]); st = r["Status"]; m = r["Method"]
        gross += amt
        by_status[st] = by_status.get(st, 0.0) + amt
        by_method[m] = by_method.get(m, 0.0) + amt
        if st == "Settled":
            settled += amt
leak = by_status.get("Failed",0)+by_status.get("Refunded",0)+by_status.get("Chargeback",0)
leak_pct = leak/gross*100
settled_pct = settled/gross*100

# ---- load daily ----
days=[]
with open(os.path.join(OUTD, "daily_reconciliation.csv")) as f:
    for r in csv.DictReader(f):
        days.append(dict(date=r["Date"], cap=int(r["Captured"]),
                         settled=int(r["Settled"]), uns=int(r["Unsettled"])))
total_uns = sum(d["uns"] for d in days)

# ---- SVG: daily unsettled trend ----
W,H,PADL,PADR,PADT,PADB = 900,260,60,20,20,40
xs=len(days); mx=max(d["uns"] for d in days); mn=min(d["uns"] for d in days)
def X(i): return PADL+(W-PADL-PADR)*i/(xs-1)
def Y(v): return PADT+(H-PADT-PADB)*(1-(v-mn)/(mx-mn) if mx>mn else .5)
pts=" ".join(f"{X(i):.1f},{Y(d['uns']):.1f}" for i,d in enumerate(days))
grid=""
for g in range(5):
    v=mn+(mx-mn)*g/4; y=Y(v)
    grid+=f'<line x1="{PADL}" y1="{y:.1f}" x2="{W-PADR}" y2="{y:.1f}" class="grid"/>'
    grid+=f'<text x="{PADL-8}" y="{y+4:.1f}" class="ytick">{v:.0f}</text>'
xticks=""
for i,d in enumerate(days):
    if d["date"].endswith("-01"):
        lbl=dt.date.fromisoformat(d["date"]).strftime("%b")
        xticks+=f'<text x="{X(i):.1f}" y="{H-PADB+20:.1f}" class="xtick">{lbl}</text>'

# ---- status bars ----
order=["Settled","Failed","Refunded","Chargeback","Pending"]
colors={"Settled":"#2e7d55","Failed":"#e4572e","Refunded":"#e0a526","Chargeback":"#c0392b","Pending":"#5a86b3"}
smax=max(by_status.values())
BW,BH=490,230; bars=""; labels=""; bar_w=66; gap=22; x0=55
present=[s for s in order if s in by_status]
for i,s in enumerate(present):
    val=by_status[s]; bh=(BH-50)*val/smax; x=x0+i*(bar_w+gap); y=BH-30-bh
    bars+=f'<rect x="{x}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{colors[s]}"/>'
    bars+=f'<text x="{x+bar_w/2}" y="{y-6:.1f}" class="bval">${val/1e6:.1f}M</text>'
    labels+=f'<text x="{x+bar_w/2}" y="{BH-12}" class="blabel">{s}</text>'

html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Payments Reconciliation Dashboard</title>
<style>
:root{{--bg:#f4f6fa;--card:#fff;--ink:#1A1A2E;--accent:#0F3460;--gray:#555;--line:#e2e8f0;--leak:#e4572e;}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:'Segoe UI',Calibri,system-ui,sans-serif;background:var(--bg);color:var(--ink);}}
.wrap{{max-width:1000px;margin:0 auto;padding:20px 16px 40px;}}
header{{background:var(--accent);color:#fff;border-radius:12px;padding:18px 22px;margin-bottom:16px;}}
header h1{{margin:0;font-size:20px;}} header p{{margin:4px 0 0;font-size:13px;opacity:.85;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px;}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;}}
.kpi .label{{font-size:11px;text-transform:uppercase;letter-spacing:.6px;color:var(--gray);}}
.kpi .val{{font-size:23px;font-weight:700;margin-top:4px;color:var(--accent);}}
.kpi .val.leak{{color:var(--leak);}} .kpi .sub{{font-size:11px;color:var(--gray);margin-top:2px;}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-bottom:16px;}}
.panel h2{{margin:0 0 10px;font-size:13px;text-transform:uppercase;letter-spacing:.6px;color:var(--accent);}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:16px;}}
svg{{width:100%;height:auto;display:block;}}
.grid{{stroke:var(--line);stroke-width:1;}}
.ytick,.xtick{{fill:var(--gray);font-size:11px;}} .ytick{{text-anchor:end;}} .xtick{{text-anchor:middle;}}
.line{{fill:none;stroke:var(--leak);stroke-width:2;}}
.bval{{fill:var(--ink);font-size:12px;font-weight:700;text-anchor:middle;}}
.blabel{{fill:var(--gray);font-size:11px;text-anchor:middle;}}
.foot{{font-size:11px;color:var(--gray);margin-top:8px;text-align:center;}}
@media(max-width:720px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.row{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<header><h1>Payments Reconciliation &amp; Revenue Leakage</h1>
<p>140,000 payments reconciled over 90 days &middot; gross captured vs. settled</p></header>
<div class="kpis">
<div class="kpi"><div class="label">Gross Captured</div><div class="val">${gross/1e6:.2f}M</div><div class="sub">140,000 payments</div></div>
<div class="kpi"><div class="label">Settled</div><div class="val">${settled/1e6:.2f}M</div><div class="sub">{settled_pct:.1f}% of gross</div></div>
<div class="kpi"><div class="label">Revenue Leakage</div><div class="val leak">{leak_pct:.1f}%</div><div class="sub">${leak/1e3:.0f}K flagged</div></div>
<div class="kpi"><div class="label">Unsettled Items</div><div class="val">{total_uns:,}</div><div class="sub">surfaced over 90 days</div></div>
</div>
<div class="panel"><h2>Daily Unsettled / Pending Transactions</h2>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Daily unsettled line chart">{grid}<polyline class="line" points="{pts}"/>{xticks}</svg>
</div>
<div class="row">
<div class="panel"><h2>Volume by Settlement Status</h2>
<svg viewBox="0 0 {BW} {BH}" role="img" aria-label="Volume by status">{bars}{labels}</svg></div>
<div class="panel"><h2>Captured Volume by Method</h2>
{"".join(f'<div style="margin:9px 0"><div style="display:flex;justify-content:space-between;font-size:13px"><span>{m}</span><span style="font-weight:700">${v/1e6:.2f}M</span></div><div style="height:8px;background:#eef2f7;border-radius:4px;margin-top:3px"><div style="height:8px;width:{v/max(by_method.values())*100:.0f}%;background:#0F3460;border-radius:4px"></div></div></div>' for m,v in sorted(by_method.items(), key=lambda x:-x[1]))}
</div>
</div>
<div class="foot">Built from a reproducible Python + SQL pipeline &middot; figures computed from the project dataset (synthetic)</div>
</div></body></html>"""
with open(OUT,"w") as f: f.write(html)
print("dashboard written:", OUT)
print(f"gross ${gross:,.0f} | settled {settled_pct:.1f}% | leakage {leak_pct:.1f}% (${leak:,.0f}) | unsettled {total_uns:,}")
