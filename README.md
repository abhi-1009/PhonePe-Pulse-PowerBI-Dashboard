<div align="center">

# 📱 PhonePe Pulse Data Visualization and Exploration

### Fintech analytics: an interactive Power BI geo-dashboard of India's digital payments

**From six raw CSV files to a MySQL star schema and a 7-page, story-driven Power BI dashboard.**

[![Video](https://img.shields.io/badge/🎥_VIDEO-Watch_the_walkthrough-5F259F?style=for-the-badge)](docs/PhonePe_Pulse_VideoExplanation.mp4)
[![Report](https://img.shields.io/badge/📄_REPORT-Analysis_report_PDF-00A3E0?style=for-the-badge)](docs/PhonePe_Pulse_Analysis_Report.pdf)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data_cleaning-150458?logo=pandas&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-Loader-D71F00?logo=sqlalchemy&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-24_measures-5F259F)
![Data](https://img.shields.io/badge/Data-PhonePe_Pulse_2018–2022-5F259F)

**[📄 Analysis report](docs/PhonePe_Pulse_Analysis_Report.pdf)** ·
**[📊 Dashboard PDF](docs/phonepe_pulse.pdf)** ·
**[🧮 SQL checks and queries](03_check_and_analyse.sql)** ·
**[📸 Screenshots](images/)**

</div>

---

## 📖 Overview

PhonePe is one of India's largest digital payment apps. Its **PhonePe Pulse** data covers transactions, users and phone brands across every state and district. This project turns that data into a decision-ready dashboard:

1. **Clean and merge** the 6 provided CSV files with Python (pandas).
2. **Store** them in a MySQL **star schema** (3 dimension + 6 fact tables).
3. **Check** data accuracy with SQL (row counts, duplicates, district totals = state totals).
4. **Visualise** everything in a **7-page Power BI dashboard** with an India map, 10 dropdowns, drill-down and story bookmarks.
5. **Recommend** where PhonePe should expand next.

### 🎯 Business questions
| Question | Where it is answered |
|---|---|
| 💰 How much money moves through PhonePe, and how fast is it growing? | Overview, Growth & KPIs |
| 🗺️ Which states, regions and districts lead, and which lag? | India Map, Districts |
| 💳 How are people paying: peer-to-peer, merchants, bills? | Transactions |
| 👥 How many users are there, and how actively do they transact? | Users & Brands |
| 🚀 Where should PhonePe expand next? | Insights, Analysis report |

---

## 📊 Headline numbers (2018 Q1 – 2022 Q4)

| KPI | Value |
|---|---|
| Transaction value | **₹121.4 lakh crore** |
| Transaction volume | **7,172 crore** transactions |
| Average ticket | **₹1,693** |
| Value CAGR 2018–22 | **150.8%** |
| YoY value growth 2022 | **85.7%** |
| Registered users (2022 Q4) | **43.4 crore** (about 9× since 2018) |
| Transactions per user (2022 Q4) | **27.7** per quarter |

---

## ✨ Dashboard pages

| Page | What you can do |
|---|---|
| 🏠 **Overview** | 5 KPI cards, value + YoY combo chart, payment-type donut, India map, Top 5 states |
| 🗺️ **India Map** | Colour the map by any KPI with the **Metric** dropdown; dynamic **Top N** ranking |
| 💳 **Transactions** | Payment mix over time, value vs count share, state table, **Region → State drill-down** |
| 👥 **Users & Brands** | User growth, phone-brand shares, transactions per user by state |
| 🏙️ **Districts** | Top 10 districts, state/district treemap, PhonePe's top-district list |
| 📈 **Growth & KPIs** | YoY, QoQ and CAGR cards, state × year matrix, quarterly growth line, CAGR by state |
| 💡 **Insights** | Key findings and expansion recommendations |

### 🎛️ The 10 dropdowns
`Year` · `Quarter` · `Region` · `State` · `District` · `Transaction Type` · `Mobile Brand` · `Metric` · `Top N` · `View By`

Year, Quarter, Region and State stay in sync across pages. A **Reset filters** button clears everything, and a page navigator moves between pages.

### 📸 Screenshots

<p align="center">
  <img src="images/1_Overview.png" width="48%" alt="Overview">
  <img src="images/2_India_Map.png" width="48%" alt="India Map">
</p>
<p align="center">
  <img src="images/3_Transactions.png" width="48%" alt="Transactions">
  <img src="images/4_Users%26Brands.png" width="48%" alt="Users and Brands">
</p>
<p align="center">
  <img src="images/5_Districts.png" width="48%" alt="Districts">
  <img src="images/6_Growth%26KPIs.png" width="48%" alt="Growth and KPIs">
</p>
<p align="center">
  <img src="images/7_Insights.png" width="97%" alt="Insights">
</p>

---

## 📚 Data story (bookmarks)

Eight bookmarks walk the viewer through the findings (Power BI: **View → Bookmarks → View**):

| # | Bookmark | Message |
|---|---|---|
| 1 | Big picture | ₹121.4 lakh crore, 7,172 crore transactions, 150.8% CAGR |
| 2 | COVID dip | 2020 Q2 is the only falling quarter (−1.9%), then +47.5% |
| 3 | Merchant shift | Merchant payments grew from 10% to 53% of all transactions |
| 4 | South leads | The South holds ~40% of value; Telangana is #1 |
| 5 | Engagement gap | Telangana 70.9 transactions per user vs Uttar Pradesh 18.3 |
| 6 | North East | Only 1.3% of value but the fastest user growth (5.2×) |
| 7 | City leaders | Bengaluru Urban and Hyderabad lead; 71% of value is outside the top 10 districts |
| 8 | Recommendations | The expansion plan |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A["6 PhonePe Pulse CSV files"] --> B["00_inspect_dataset.py check files and columns"]
    B --> C["02_load_to_mysql.py clean, standardise, build dimensions"]
    C --> D[("MySQL phonepe_pulse star schema")]
    C --> E[("clean_csv backup")]
    D --> F["03_check_and_analyse.sql 6 checks + 12 queries"]
    D --> G["Power BI Desktop 24 DAX measures, 7 pages"]
    G --> H["PDF export, screenshots, video"]
```

### 📦 Data at a glance
| File | Rows | Grain |
|---|---|---|
| aggregated_transaction.csv | 3,594 | State × quarter × payment type |
| aggregated_user.csv | 6,732 | State × quarter × phone brand |
| map_transaction.csv | 14,636 | District × quarter |
| map_user.csv | 14,640 | District × quarter |
| top_transaction.csv | 5,920 | Top 10 districts per state × quarter |
| top_user.csv | 5,920 | Top 10 districts per state × quarter |

36 states/UTs · 732 districts · 20 quarters (2018 Q1 – 2022 Q4)

---

## 🗄️ Database design (star schema)

```mermaid
erDiagram
    dim_state ||--o{ agg_transaction : state_key
    dim_state ||--o{ agg_user : state_key
    dim_state ||--o{ map_transaction : state_key
    dim_state ||--o{ map_user : state_key
    dim_state ||--o{ top_transaction : state_key
    dim_state ||--o{ top_user : state_key
    dim_period ||--o{ agg_transaction : period_key
    dim_period ||--o{ map_transaction : period_key
    dim_district ||--o{ map_transaction : district_key
    dim_district ||--o{ map_user : district_key
    dim_district ||--o{ top_transaction : district_key
    dim_district ||--o{ top_user : district_key
```

| Table | Type | One row means |
|---|---|---|
| `dim_state` | Dimension | A state/UT with display name, region and map location |
| `dim_period` | Dimension | A quarter (`period_key` 20213 = 2021 Q3, `period_index` 1–20) |
| `dim_district` | Dimension | A district and its state |
| `agg_transaction` | Fact | State × quarter × payment type: count and value |
| `agg_user` | Fact | State × quarter × phone brand: users and share |
| `map_transaction` / `map_user` | Fact | District × quarter: value, count, registered users |
| `top_transaction` / `top_user` | Fact | PhonePe's top 10 districts per state and quarter |

**Design decisions**
- ⭐ A **star schema** with 16 one-to-many relationships lets one slicer filter every fact table.
- 🔑 `state_key` and `district_key` are normalised join keys, so different spellings in different files still match.
- 📅 `period_index` numbers the quarters 1–20, which makes "previous quarter" simple in DAX.
- ⚡ Every fact table is indexed on `(state_key, period_key)`.

---

## 🧮 KPIs and DAX

<details>
<summary><b>Click to see the 24 measures</b></summary>

| Group | Measures |
|---|---|
| Core KPIs | Total Amount, Amount (Cr), Total Transactions, Transactions (Cr), Avg Transaction Value |
| Users and engagement | Registered Users, Registered Users (Cr), Txn per User, Brand Users, Brand Share % |
| Growth | Amount PY, YoY Growth %, Transactions PY, YoY Txn Growth %, Amount Prev Qtr, QoQ Growth %, CAGR % |
| Ranking and share | State Share %, State Rank, District Amount (Cr), Top District Amount (Cr) |
| Dropdown helpers | Selected Metric, Selected Metric Title, Show in Top N |

**KPI groups required by the brief:** transaction **volume** (Transactions), user **engagement** (Txn per User, Registered Users) and **revenue** (Amount, Avg Transaction Value).

</details>

---

## 📁 Project structure

```
PhonePe_Pulse/
├── data/                         # the 6 source CSV files
├── docs/
│   ├── PhonePe_Pulse_Analysis_Report.pdf   # full analysis report
│   └── phonepe_pulse.pdf                   # PDF export of the dashboard
├── images/                       # screenshots of the 7 pages
├── 00_inspect_dataset.py         # step 0: list files, columns and target tables
├── 01_create_database.sql        # step 1: create the database, 9 tables and indexes
├── 02_load_to_mysql.py           # step 2: clean, build dimensions, load MySQL, write clean_csv/
├── 03_check_and_analyse.sql      # step 3: 6 data checks + 12 analysis queries
├── phonepe_pulse.pbix            # the Power BI dashboard
├── PhonePe_theme.json            # Power BI colour theme
├── .env.example                  # template for your MySQL password
├── .gitignore
├── requirements.txt
└── README.md
```

> 🔒 **Local only, never committed:** `.env` (your MySQL password), `.venv/` and `clean_csv/` (recreated by the loader).

---

## 🚀 Getting started (local)

**Prerequisites:** Python 3.11+, MySQL Server 8 + MySQL Workbench, Power BI Desktop and MySQL Connector/NET (so Power BI can read MySQL).

```bash
# 1. Get the code
git clone https://github.com/abhi-1009/PhonePe-Pulse-PowerBI-Dashboard.git
cd PhonePe-Pulse-PowerBI-Dashboard

# 2. Create a virtual environment and install packages
python -m venv .venv
.venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 3. Create your private settings file
copy .env.example .env            # then put your MySQL password in .env

# 4. Build and load the database
#    MySQL Workbench: run 01_create_database.sql
python 00_inspect_dataset.py data
python 02_load_to_mysql.py data
#    MySQL Workbench: run 03_check_and_analyse.sql (all checks should pass)

# 5. Open the dashboard
#    Open phonepe_pulse.pbix in Power BI Desktop > Home > Refresh
```

**New data later:** add the new CSV files to `data/`, rerun `02_load_to_mysql.py`, then click **Refresh** in Power BI. Every page updates.

---

## 🔍 Data accuracy checks

| Check (`03_check_and_analyse.sql`) | Result |
|---|---|
| Row counts match the source files | ✅ all 6 tables |
| Years and quarters complete | ✅ 20 quarters |
| State names not matching the master list | ✅ 0 rows |
| Negative amounts or counts | ✅ 0 rows |
| Duplicate rows | ✅ 0 rows |
| District totals = state totals | ✅ 0.00% difference |
| Dashboard numbers cross-checked with SQL | ✅ |
| Live refresh test (change in MySQL → Power BI Refresh) | ✅ |

---

## 💡 Key insights

- 📈 **Hyper-growth that is maturing:** value CAGR 150.8%, but quarterly growth fell from +77% (2018 Q2) to +7–17% in 2022.
- 🦠 **COVID dip:** 2020 Q2 is the only falling quarter (−1.9%), followed by a +47.5% rebound.
- 🛒 **Merchant shift:** merchant payments rose from 10% to 53% of transactions (2018–22). Peer-to-peer still carries 80% of value.
- 🗺️ **Concentrated geography:** the top 5 states hold 54% of value. The South holds ~40%, the North East only 1.3%.
- 🏆 **Telangana leads:** #1 by value, 198% CAGR, 70.9 transactions per user (India: 27.7).
- 📱 **Budget Android:** Xiaomi, Samsung, Vivo and Oppo phones make up ~75% of users.

## 🚀 Expansion recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Activate under-engaged users with merchant QR onboarding and cashback | UP 18.3, WB 15.9, TN 17.4, Gujarat 15.2 transactions per user; Thane, Surat, Chennai far below average |
| 2 | Keep growing merchant payments | 10% → 53% of transactions |
| 3 | Expand in the North East with regional-language campaigns | 1.3% of value, fastest user growth (5.2×) |
| 4 | Grow higher-value services (bill pay, insurance, investments) | Average ticket fell ₹1,836 → ₹1,635 |
| 5 | Look beyond the metros | 71% of value is outside the top 10 districts |
| 6 | Track QoQ growth and engagement every month | Growth is maturing |

---

## 🧗 Challenges and how they were solved

| Challenge | Solution |
|---|---|
| State names came in several formats (`andaman-&-nicobar-islands`, Orissa, NCT of Delhi) | A normalised `state_key` plus an alias list maps every spelling to one of 36 official names |
| District spellings differed between files ("Central Delhi" vs "Central") | The loader strips "district", uses Title Case and matches top-file names to map-file names |
| Registered users is a running total, so summing quarters over-counts | DAX takes only the latest quarter in the current filter |
| YoY compared all years against last year when no year was selected | The measure compares the latest year in view with the year before, for the same quarters |
| Power BI disabled relationships because of two paths between tables | Removed the extra links and kept a clean star schema (16 active relationships) |
| The old Map and Filled map visuals were retired | Used the **Azure Map** visual with a "State, India" location field |
| The Reset bookmark wiped Top N filters on new visuals | Bookmark set to Data only (not Display), updated after all visuals were finished |
| Payment-type colours changed between charts and in the PDF | Fixed one colour per payment type in every chart |

---

## ✅ Evaluation checklist

| Metric from the project brief | How this project meets it |
|---|---|
| Geo visual maps in Power BI | Azure maps on Overview and India Map, coloured by any KPI, with state tooltips |
| At least 10 dropdowns | Year, Quarter, Region, State, District, Transaction Type, Mobile Brand, Metric, Top N, View By |
| Data accuracy | Cleaning pipeline, 6 SQL checks, district = state totals, SQL cross-checks, live refresh |
| Dashboard functionality | Cross-filtering, synced slicers, Region → State drill-down, tooltips, navigator, Reset, bookmarks |
| Top users and top transactions | Top N states, Top 10 districts, top-district list, brands, users by state |
| CAGR / YoY trends | CAGR, YoY and QoQ measures, state × year matrix, QoQ line |
| KPIs: volume, engagement, revenue | Transactions, Txn per User, Registered Users, Amount, Avg Transaction Value |
| Reproducible work and documentation | Numbered scripts, run steps, analysis report, this README |
| Narrative and recommendations | 8 story bookmarks, video walkthrough, expansion plan |

---

## ⚠️ Limitations and future work

- ⏳ Data covers 2018 Q1 – 2022 Q4; newer quarters need a new extract.
- 📱 Brand data ends at 2022 Q1; the dataset has no insurance tables and no app-open counts.
- 💰 Transaction value is used as a revenue proxy; PhonePe's real revenue (fees) is not in the data.

**Ideas:** schedule automatic refreshes, publish to Power BI Service, add pincode-level maps, and add newer quarters as PhonePe releases them.

---

## 🙏 Acknowledgements

- **PhonePe** for publishing the Pulse data
- **Microsoft Power BI** and **MySQL** for the tools
- The mentors and project sessions that guided the build, and the open-source communities behind Python, pandas and SQLAlchemy

---

<div align="center">

### 👤 Author

**Abhijit Sinha**

[![GitHub](https://img.shields.io/badge/GitHub-abhi--1009-181717?style=flat&logo=github)](https://github.com/abhi-1009)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Abhijit_Sinha-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/abhijit-sinha-053b159a)
[![Email](https://img.shields.io/badge/Email-sinhaabhijit12@yahoo.com-6001D2?style=flat&logo=yahoo&logoColor=white)](mailto:sinhaabhijit12@yahoo.com)

⭐ If you found this project useful, please star the repository.

</div>
