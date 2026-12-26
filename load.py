import sqlite3
import pandas as pd
from config import DATA_DIR, CSV_PATH, DB_PATH

def save(records):
    """Merge new records with the old CSV, so reruns add no duplicates."""
    DATA_DIR.mkdir(exist_ok=True)
    df = pd.DataFrame(records)
    if CSV_PATH.exists():
        old = pd.read_csv(CSV_PATH)[df.columns]
        df = pd.concat([old, df])
    # same id = same launch, keep the newest version
    df = df.drop_duplicates(subset="id", keep="last")
    df.to_csv(CSV_PATH, index=False)  # index=False: no extra row-number column

    con = sqlite3.connect(DB_PATH)  # database copy of the same data
    df.to_sql("launches", con, if_exists="replace", index=False)
    con.close()
    print("Rows in CSV:", len(pd.read_csv(CSV_PATH)))