# Payments Reconciliation & Revenue Leakage

Reconcile a large batch of payment transactions, quantify revenue leakage, and
surface unsettled items for follow-up. Built in Python and SQL-style pandas on a
synthetic payments dataset, so the whole pipeline is fully reproducible.

## Dashboard

![Reconciliation dashboard preview](docs/dashboard_preview.png)

The built dashboard is included at
[`dashboard/Reconciliation_Dashboard.html`](dashboard/Reconciliation_Dashboard.html) —
open it in any browser.

## What it does

1. Generates a synthetic dataset of **140,000 payments over 90 days** across
   Card, ACH, Wallet, and BNPL, each with a settlement status
   (Settled / Failed / Refunded / Chargeback / Pending).
2. Reconciles gross captured volume against settled volume.
3. Quantifies **revenue leakage** from failed, refunded, and chargeback
   transactions.
4. Produces a daily reconciliation view and surfaces **unsettled/pending items**
   for follow-up.

## Results (from the generated run)

| Metric | Value |
| --- | --- |
| Payments reconciled | 140,000 over 90 days |
| Gross captured | $7,373,101 |
| Settled | $6,504,567 (88.2% of gross) |
| **Revenue leakage flagged** | **9.0% of gross ($665,970)** |
| Unsettled / pending surfaced | 16,759 across 90 days |

### Captured volume by settlement status

| Status | Volume | Share of gross |
| --- | --- | --- |
| Settled | $6,504,567 | 88.2% |
| Failed | $322,193 | 4.4% |
| Refunded | $254,254 | 3.4% |
| Pending | $202,563 | 2.7% |
| Chargeback | $89,524 | 1.2% |

Revenue leakage = Failed + Refunded + Chargeback = **$665,970 (9.0% of gross)**.

Figures are deterministic (fixed random seed); the values above come directly
from the generated `outputs/`.

## Run it

```bash
pip install -r requirements.txt
python src/payments_reconciliation.py   # runs the reconciliation -> outputs/
python src/build_dashboard.py           # builds dashboard/Reconciliation_Dashboard.html
```

Outputs are written to `outputs/`:
- `payments.csv` — the raw transaction dataset (regenerated on run)
- `daily_reconciliation.csv` — captured vs. settled vs. unsettled by day

## Tech

Python, pandas, NumPy. SQL-style group-by and aggregation logic.

## Repo structure

```
payments-reconciliation-revenue-leakage/
├── src/
│   ├── payments_reconciliation.py   # reconciliation pipeline
│   └── build_dashboard.py           # renders the HTML dashboard
├── dashboard/Reconciliation_Dashboard.html
├── docs/dashboard_preview.png
├── outputs/                         # daily_reconciliation.csv tracked; raw data regenerated on run
├── requirements.txt
├── LICENSE
└── README.md
```

## Push to GitHub

```bash
git init
git add .
git commit -m "Payments reconciliation & revenue leakage"
git branch -M main
git remote add origin https://github.com/<your-username>/payments-reconciliation-revenue-leakage.git
git push -u origin main
```

> Data is synthetic and generated locally; no real payment data is used.
