"""
General Project 1: Payments Reconciliation & Revenue Leakage (fintech / e-commerce)
Synthetic payment transactions -> reconcile gross vs settled, trend failed,
refunded, and chargeback transactions, and quantify revenue leakage.
Same skills as toll reconciliation, in a common payments domain.
"""
import os, numpy as np, pandas as pd, datetime as dt
np.random.seed(61)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","outputs"); os.makedirs(OUT, exist_ok=True)

N=140000
start=dt.date(2026,8,1)
methods=["Card","ACH","Wallet","BNPL"]
status=["Settled","Failed","Refunded","Chargeback","Pending"]
rows=[]
for i in range(1,N+1):
    day=start+dt.timedelta(days=int(np.random.randint(0,90)))
    amt=round(max(1,np.random.gamma(2.4,22)),2)
    st=np.random.choice(status,p=[0.88,0.045,0.035,0.012,0.028])
    rows.append([f"Pmt-{i:07d}",day.isoformat(),np.random.choice(methods),amt,st])
df=pd.DataFrame(rows,columns=["PaymentID","Date","Method","Amount","Status"])
df.to_csv(os.path.join(OUT,"payments.csv"),index=False)

gross=df["Amount"].sum()
settled=df.loc[df.Status=="Settled","Amount"].sum()
fail=df[df.Status=="Failed"]; ref=df[df.Status=="Refunded"]; cb=df[df.Status=="Chargeback"]
leak=fail["Amount"].sum()+ref["Amount"].sum()+cb["Amount"].sum()
daily=df.groupby("Date").agg(Captured=("PaymentID","count"),
    Settled=("Status",lambda s:(s=="Settled").sum())).reset_index()
daily["Unsettled"]=daily["Captured"]-daily["Settled"]
daily.to_csv(os.path.join(OUT,"daily_reconciliation.csv"),index=False)

print("=== GENERAL PROJECT 1 (Payments Reconciliation) ===")
print(f"Payments reconciled: {len(df):,} over 90 days | Gross: ${gross:,.0f}")
print(f"Settled: ${settled:,.0f} ({settled/gross*100:.1f}% of gross)")
print(f"Failed {len(fail)/len(df)*100:.1f}% | Refunded {len(ref)/len(df)*100:.1f}% | Chargebacks {len(cb)/len(df)*100:.1f}%")
print(f"Revenue leakage flagged: {leak/gross*100:.1f}% of gross (${leak:,.0f})")
print(f"Unsettled/pending transactions surfaced: {int(daily['Unsettled'].sum()):,} across 90 days")
