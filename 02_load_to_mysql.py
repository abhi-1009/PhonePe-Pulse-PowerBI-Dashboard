"""
PhonePe Pulse - Step 2: clean the dataset and load it into MySQL.

What it does
  1. Reads every CSV / Excel file (every sheet) in the data folder.
  2. Works out which of the 9 PhonePe tables each file is
     (aggregated / map / top  x  transaction / insurance / user).
  3. Renames columns to one standard, cleans state + district names,
     fixes years / quarters / numbers, removes duplicates.
  4. Builds dim_state, dim_period and dim_district.
  5. Empties the MySQL tables and loads the clean data.
  6. Also saves every clean table as CSV in clean_csv/ (backup for Power BI).

Before running: put your MySQL password in the .env file (see .env.example)
or type it when asked.
"""
import os
import re
import sys
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

# ---------------------------------------------------------------------
# 1. SETTINGS
# ---------------------------------------------------------------------
# If the auto-detection gets a file wrong, force it here, e.g.
#   FILE_TO_TABLE = {"Agg_Trans.csv": "agg_transaction"}
# For Excel sheets use "file.xlsx:SheetName".
FILE_TO_TABLE = {}

TABLES = [
    "agg_transaction", "agg_insurance", "agg_user",
    "map_transaction", "map_insurance", "map_user",
    "top_transaction", "top_insurance", "top_user",
]

# Columns each table must end up with (after standardising)
TABLE_COLUMNS = {
    "agg_transaction": ["state", "year", "quarter", "transaction_type", "transaction_count", "transaction_amount"],
    "agg_insurance":   ["state", "year", "quarter", "transaction_type", "transaction_count", "transaction_amount"],
    "agg_user":        ["state", "year", "quarter", "brand", "user_count", "percentage"],
    "map_transaction": ["state", "year", "quarter", "district", "transaction_count", "transaction_amount"],
    "map_insurance":   ["state", "year", "quarter", "district", "transaction_count", "transaction_amount"],
    "map_user":        ["state", "year", "quarter", "district", "registered_users"],
    "top_transaction": ["state", "year", "quarter", "entity_name", "transaction_count", "transaction_amount"],
    "top_insurance":   ["state", "year", "quarter", "entity_name", "transaction_count", "transaction_amount"],
    "top_user":        ["state", "year", "quarter", "entity_name", "registered_users"],
}

# Different spellings of the same column -> one standard name
SYNONYMS = {
    "state": ["state", "states", "state_name", "statename"],
    "year": ["year", "years", "yr"],
    "quarter": ["quarter", "quarters", "qtr", "q"],
    "transaction_type": ["transaction_type", "transacion_type", "transaction_name", "trans_type",
                         "type", "payment_type", "insurance_type"],
    "transaction_count": ["transaction_count", "transacion_count", "transactions_count", "count",
                          "trans_count", "trans_counts", "transaction_counts",
                          "insurance_count", "total_count", "txn_count"],
    "transaction_amount": ["transaction_amount", "transacion_amount", "transactions_amount", "amount",
                           "insurance_amount", "total_amount", "txn_amount"],
    "brand": ["brand", "brands", "brand_name", "user_brand", "device_brand"],
    "user_count": ["user_count", "users_count", "user_counts", "brand_count"],
    "percentage": ["percentage", "percent", "user_percentage", "pct"],
    "district": ["district", "districts", "district_name", "dist"],
    "pincode": ["pincode", "pincodes", "pin_code", "pin", "postal_code"],
    "registered_users": ["registered_users", "registeredusers", "registered_user", "registereduser",
                         "registered_users_count", "registered_user_count", "registered_user_counts"],
    "app_opens": ["app_opens", "appopens", "app_open", "appopen", "app_opens_count"],
}

# 36 states / UTs: display name -> region
STATES = {
    "Andaman and Nicobar Islands": "South", "Andhra Pradesh": "South", "Arunachal Pradesh": "North East",
    "Assam": "North East", "Bihar": "East", "Chandigarh": "North", "Chhattisgarh": "Central",
    "Dadra and Nagar Haveli and Daman and Diu": "West", "Delhi": "North", "Goa": "West",
    "Gujarat": "West", "Haryana": "North", "Himachal Pradesh": "North", "Jammu and Kashmir": "North",
    "Jharkhand": "East", "Karnataka": "South", "Kerala": "South", "Ladakh": "North",
    "Lakshadweep": "South", "Madhya Pradesh": "Central", "Maharashtra": "West", "Manipur": "North East",
    "Meghalaya": "North East", "Mizoram": "North East", "Nagaland": "North East", "Odisha": "East",
    "Puducherry": "South", "Punjab": "North", "Rajasthan": "North", "Sikkim": "North East",
    "Tamil Nadu": "South", "Telangana": "South", "Tripura": "North East", "Uttar Pradesh": "Central",
    "Uttarakhand": "Central", "West Bengal": "East",
}

# Other spellings seen in PhonePe data -> standard key
STATE_ALIASES = {
    "nct of delhi": "delhi", "new delhi": "delhi", "orissa": "odisha", "pondicherry": "puducherry",
    "andaman and nicobar": "andaman and nicobar islands", "andaman nicobar islands": "andaman and nicobar islands",
    "dadra and nagar haveli": "dadra and nagar haveli and daman and diu",
    "daman and diu": "dadra and nagar haveli and daman and diu",
    "dadara and nagar havelli": "dadra and nagar haveli and daman and diu",
    "jammu kashmir": "jammu and kashmir", "uttaranchal": "uttarakhand", "chattisgarh": "chhattisgarh",
    "telengana": "telangana",
}


# ---------------------------------------------------------------------
# 2. HELPERS
# ---------------------------------------------------------------------
def norm_text(value) -> str:
    """'andaman-&-nicobar-islands' -> 'andaman and nicobar islands'"""
    s = str(value).strip().lower()
    s = s.replace("&", " and ").replace("-", " ").replace("_", " ")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def state_key(value) -> str:
    k = norm_text(value)
    return STATE_ALIASES.get(k, k)


STATE_KEYS = {state_key(name): name for name in STATES}


def norm_col(c) -> str:
    c = re.sub(r"([a-z])([A-Z])", r"\1_\2", str(c).strip())  # appOpens -> app_Opens
    c = re.sub(r"[^a-z0-9]+", "_", c.lower())
    return c.strip("_")


def standardise_columns(df: pd.DataFrame) -> pd.DataFrame:
    lookup = {}
    for std, alts in SYNONYMS.items():
        for a in alts:
            lookup[a] = std
            lookup[a.replace("_", "")] = std
    new_cols, seen = [], set()
    for c in df.columns:
        n = norm_col(c)
        std = lookup.get(n, lookup.get(n.replace("_", ""), n))
        if std in seen:          # keep the first match, leave duplicates as they are
            std = n
        seen.add(std)
        new_cols.append(std)
    out = df.copy()
    out.columns = new_cols
    out = out.loc[:, ~out.columns.str.startswith("unnamed")]   # drop pandas index columns
    return out


def detect_table(source_name: str, cols: list):
    """Guess which of the 9 tables a file is, from its name first, then its columns."""
    if source_name in FILE_TO_TABLE:
        return FILE_TO_TABLE[source_name]
    base = source_name.split(":")[0]
    if base in FILE_TO_TABLE:
        return FILE_TO_TABLE[base]

    n = norm_col(Path(source_name.replace(":", "_")).stem.replace(".", "_") + "_" + source_name.split(":")[-1])
    words = set(n.split("_"))
    level = ("agg" if ("agg" in n or "aggregat" in n) else
             "map" if "map" in words or n.startswith("map") else
             "top" if "top" in words or n.startswith("top") else None)
    kind = ("insurance" if "insur" in n or "ins" in words else
            "user" if "user" in n else
            "transaction" if ("tran" in n or "txn" in n) else None)

    cset = set(cols)
    # fill gaps from the columns
    if kind is None:
        if {"registered_users", "app_opens"} & cset or "brand" in cset:
            kind = "user"
        elif "transaction_amount" in cset:
            kind = "transaction"
    if level is None:
        if "brand" in cset or "transaction_type" in cset:
            level = "agg"
        elif "pincode" in cset:
            level = "top"
        elif "district" in cset or "app_opens" in cset:
            level = "map"
    if kind == "user" and level is None:
        level = "agg" if "brand" in cset else ("map" if "app_opens" in cset else "top")
    if level and kind:
        return f"{level}_{kind}"
    return None


def iter_sources(folder: Path):
    """Yield (name, DataFrame) for each CSV file and each Excel sheet."""
    for path in sorted(folder.rglob("*")):
        if path.name.startswith("~$"):
            continue
        rel = str(path.relative_to(folder)).replace("\\", "/")
        suffix = path.suffix.lower()
        if suffix == ".csv":
            try:
                yield rel, pd.read_csv(path)
            except UnicodeDecodeError:
                yield rel, pd.read_csv(path, encoding="latin-1")
        elif suffix in (".xlsx", ".xls"):
            for sheet, df in pd.read_excel(path, sheet_name=None).items():
                yield f"{rel}:{sheet}", df


def to_quarter(v):
    m = re.search(r"([1-4])", str(v))
    return int(m.group(1)) if m else None


def clean_table(table: str, df: pd.DataFrame) -> pd.DataFrame:
    df = standardise_columns(df)

    # agg_user: the count column is often called "transaction_count" or "count"
    if table == "agg_user" and "user_count" not in df.columns and "transaction_count" in df.columns:
        df = df.rename(columns={"transaction_count": "user_count"})
    # top tables: district OR pincode becomes entity_name
    if table.startswith("top_"):
        if "pincode" in df.columns:
            df = df.rename(columns={"pincode": "entity_name"}); df["entity_type"] = "Pincode"
        elif "district" in df.columns:
            df = df.rename(columns={"district": "entity_name"}); df["entity_type"] = "District"
    # map tables where the district column is just called "name"
    if table.startswith("map_") and "district" not in df.columns and "name" in df.columns:
        df = df.rename(columns={"name": "district"})
    if table in ("agg_transaction", "agg_insurance") and "transaction_type" not in df.columns:
        if "name" in df.columns:
            df = df.rename(columns={"name": "transaction_type"})
        elif table == "agg_insurance":
            df["transaction_type"] = "Insurance"

    needed = TABLE_COLUMNS[table]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"{table}: missing columns {missing}. Found {list(df.columns)}. "
                         f"Add the spelling to SYNONYMS and run again.")

    keep = needed + (["entity_type"] if table.startswith("top_") else [])
    if table == "map_user" and "app_opens" in df.columns:      # only some versions of the data have it
        keep.append("app_opens")
    df = df[keep].copy()

    # --- clean values -----------------------------------------------------
    df["state_key"] = df["state"].map(state_key)
    df["state"] = df["state_key"].map(STATE_KEYS).fillna(df["state"].astype(str).str.strip().str.title())
    df["year"] = pd.to_numeric(df["year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    df["quarter"] = df["quarter"].map(to_quarter)
    df = df.dropna(subset=["year", "quarter"])
    df["year"] = df["year"].astype(int)
    df["quarter"] = df["quarter"].astype(int)
    df["period_key"] = df["year"] * 10 + df["quarter"]

    for c in ("transaction_count", "transaction_amount", "user_count", "percentage",
              "registered_users", "app_opens"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    for c in ("transaction_count", "user_count", "registered_users", "app_opens"):
        if c in df.columns:
            df[c] = df[c].round().astype("int64")

    if "transaction_type" in df.columns:
        df["transaction_type"] = df["transaction_type"].astype(str).str.strip()
    if "brand" in df.columns:
        df["brand"] = df["brand"].astype(str).str.strip()
    if "district" in df.columns:
        d = df["district"].astype(str).str.strip()
        d = d.str.replace(r"\s+district$", "", regex=True, flags=re.I).str.title()
        df["district"] = d
        df["district_key"] = df["state_key"] + "|" + d.map(norm_text)
    if "entity_name" in df.columns:
        e = df["entity_name"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
        df["entity_name"] = e.str.replace(r"\s+district$", "", regex=True, flags=re.I).str.title()
        if (df["entity_type"] == "District").all():   # lets the District slicer filter top tables too
            df["district_key"] = df["state_key"] + "|" + df["entity_name"].map(norm_text)

    before = len(df)
    df = df.drop_duplicates()
    if before != len(df):
        print(f"   removed {before - len(df):,} duplicate rows")

    order = ["state", "state_key", "year", "quarter", "period_key"] + \
            [c for c in df.columns if c not in ("state", "state_key", "year", "quarter", "period_key")]
    return df[order].reset_index(drop=True)


def build_dims(clean: dict):
    dim_state = pd.DataFrame(
        [(state_key(n), n, r, f"{n}, India") for n, r in STATES.items()],
        columns=["state_key", "state_name", "region", "map_location"])

    periods = pd.concat([d[["year", "quarter"]] for d in clean.values()]).drop_duplicates()
    periods = periods.sort_values(["year", "quarter"]).reset_index(drop=True)
    periods["period_key"] = periods["year"] * 10 + periods["quarter"]
    periods["period_label"] = periods["year"].astype(str) + " Q" + periods["quarter"].astype(str)
    periods["period_index"] = range(1, len(periods) + 1)
    dim_period = periods[["period_key", "year", "quarter", "period_label", "period_index"]]

    frames = [d[["district_key", "state_key", "district"]] for t, d in clean.items() if "district" in d]
    dim_district = (pd.concat(frames).drop_duplicates("district_key").sort_values("district_key")
                    if frames else pd.DataFrame(columns=["district_key", "state_key", "district"]))
    return {"dim_state": dim_state, "dim_period": dim_period, "dim_district": dim_district}


def get_engine():
    if os.getenv("DB_URL"):                     # used only for testing
        return create_engine(os.getenv("DB_URL"))
    env = Path(__file__).with_name(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    password = os.getenv("MYSQL_PASSWORD") or getpass.getpass("MySQL password: ")
    url = URL.create("mysql+pymysql",
                     username=os.getenv("MYSQL_USER", "root"), password=password,
                     host=os.getenv("MYSQL_HOST", "localhost"), port=int(os.getenv("MYSQL_PORT", "3306")),
                     database=os.getenv("MYSQL_DB", "phonepe_pulse"))
    return create_engine(url)


def write_table(engine, name: str, df: pd.DataFrame):
    insp = inspect(engine)
    exists = insp.has_table(name)
    if exists:
        db_cols = [c["name"] for c in insp.get_columns(name)]
        df = df[[c for c in df.columns if c in db_cols]]
        with engine.begin() as con:
            con.execute(text(f"DELETE FROM {name}"))
    df.to_sql(name, engine, if_exists="append", index=False, chunksize=1000, method="multi")


# ---------------------------------------------------------------------
# 3. MAIN
# ---------------------------------------------------------------------
def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
    if not folder.exists():
        sys.exit(f"Folder not found: {folder.resolve()}")

    parts = {t: [] for t in TABLES}
    for name, raw in iter_sources(folder):
        table = detect_table(name, standardise_columns(raw).columns.tolist())
        if table not in parts:
            print(f"SKIPPED  {name}  (could not tell which table it is - add it to FILE_TO_TABLE)")
            continue
        print(f"READ     {name:<45} -> {table:<16} {len(raw):>9,} rows")
        parts[table].append(clean_table(table, raw))

    clean = {t: pd.concat(p, ignore_index=True).drop_duplicates() for t, p in parts.items() if p}
    missing = [t for t in TABLES if t not in clean and "insurance" not in t]   # insurance is optional
    if missing:
        print(f"\nWARNING: no file found for {missing}")

    # states that did not match the 36 official names
    bad = sorted({s for d in clean.values() for s in d.loc[~d["state_key"].isin(STATE_KEYS), "state"].unique()})
    if bad:
        print(f"\nWARNING: unknown state names {bad} - add them to STATE_ALIASES")

    dims = build_dims(clean)

    # top tables sometimes spell a district differently from map tables
    # (e.g. 'Central Delhi' vs 'Central'): try dropping the state name from the end
    known = set(dims["dim_district"]["district_key"])
    for t in ("top_transaction", "top_user", "top_insurance"):
        if t in clean and "district_key" in clean[t]:
            def fix(k):
                if k in known:
                    return k
                st, d = k.split("|", 1)
                alt = st + "|" + re.sub(r"\s+" + re.escape(st) + "$", "", d)
                return alt if alt in known else k
            clean[t]["district_key"] = clean[t]["district_key"].map(fix)

    all_tables = {**dims, **clean}

    out = Path(__file__).with_name("clean_csv")
    out.mkdir(exist_ok=True)
    engine = get_engine()
    print()
    for name, df in all_tables.items():
        df.to_csv(out / f"{name}.csv", index=False)
        write_table(engine, name, df)
        print(f"LOADED   {name:<16} {len(df):>9,} rows")
    print(f"\nDone. Clean CSV copies saved in {out.resolve()}")


if __name__ == "__main__":
    main()
