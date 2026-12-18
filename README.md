# PhonePe Pulse Data Visualization and Exploration (Power BI + MySQL)

Interactive geo-visualisation dashboard of PhonePe Pulse data (2018 Q1 – 2022 Q4) built with
Python (cleaning + loading), MySQL (storage + SQL analysis) and Power BI (dashboard).

## Folder
| File | What it does |
| --- | --- |
| `data/` | The 6 dataset CSV files (not uploaded to GitHub) |
| `00_inspect_dataset.py` | Shows rows, columns and target table for every file |
| `01_create_database.sql` | Creates the `phonepe_pulse` database: 3 dimension + 6 fact tables |
| `02_load_to_mysql.py` | Cleans names, years, quarters and numbers, builds the dimension tables and loads MySQL |
| `03_check_and_analyse.sql` | Data-quality checks + 12 analysis queries (top/bottom, YoY, QoQ, CAGR, share) |
| `clean_csv/` | Clean copies of every table (created by the loader) |
| `phonepe_pulse.pbix` | The Power BI dashboard (7 pages, 24 DAX measures, 10 dropdowns, 8 story bookmarks) |
| `PhonePe_theme.json` | Power BI colour theme |
| `docs/PhonePe_Pulse_Analysis_Report.pdf` | Full analysis report: method, KPIs, findings, expansion plan |
| `docs/dashboard.pdf` | PDF export of all dashboard pages |
| `images/` | Screenshots of each page |

## Run it
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # then put your MySQL password in .env
# run 01_create_database.sql in MySQL Workbench
python 02_load_to_mysql.py data
```
Then run `03_check_and_analyse.sql` (all checks should pass), open `phonepe_pulse.pbix` in Power BI Desktop and click **Refresh**.
To add new data later: put the new CSV files in `data/`, rerun `02_load_to_mysql.py`, and click **Refresh**.

## Dashboard
7 pages (Overview, India Map, Transactions, Users & Brands, Districts, Growth & KPIs, Insights)
with 10 dropdown slicers: Year, Quarter, Region, State, District, Transaction Type, Mobile Brand,
Metric, Top N and View By.

## Story bookmarks
Big picture → COVID dip → Merchant shift → South leads → Engagement gap → North East → City leaders → Recommendations (play with View > Bookmarks > View).

## Key insights
- ₹121.4 lakh crore moved in 7,172 crore transactions between 2018 and 2022; value grew at a 151% CAGR.
- Peer-to-peer payments carry 80% of the value, while merchant payments make up 46% of the transaction count.
- The top 5 states (Telangana, Maharashtra, Karnataka, Andhra Pradesh, Rajasthan) hold 54% of the value.
- 2020 Q2 (the COVID lockdown) is the only quarter where value fell (-1.9%).
- Registered users grew about 9 times, from 4.7 crore to 43.4 crore.
- Merchant payments rose from 10% of transactions (2018) to 53% (2022).

## Expansion recommendations
- Activate under-engaged users in Uttar Pradesh, West Bengal, Tamil Nadu and Gujarat (and districts like Thane, Surat, Chennai).
- Keep growing merchant payments, the main volume engine.
- Expand in the North East (1.3% of value, fastest user growth).
- Grow higher-value services (bill pay, insurance, investments) as ticket sizes fall.

## Author
**Abhijit Sinha** — [GitHub @abhi-1009](https://github.com/abhi-1009)
