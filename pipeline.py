import pandas as pd
from pydantic import ValidationError
from config import DATA_DIR, REJECTED_PATH
from extract import fetch_launches
from transform import clean
from models import Launch
from load import save

def validate(df):
    """Split rows into valid records and rejected ones (with the reason)."""
    valid, bad = [], []
    for row in df.to_dict("records"):
        try:
            valid.append(Launch(**row).model_dump(mode="json"))
        except ValidationError as e:
            err = e.errors()[0]
            bad.append({**row, "error": f"{err['loc'][0]}: {err['msg']}"})
    return valid, bad

def run():
    raw = fetch_launches()                      # Extract
    if not raw:
        print("Nothing fetched, old files are unchanged")
        return
    valid, bad = validate(clean(raw))           # Transform + validate
    print(f"Valid: {len(valid)}, rejected: {len(bad)}")
    DATA_DIR.mkdir(exist_ok=True)
    pd.DataFrame(bad).to_csv(REJECTED_PATH, index=False)
    if valid:
        save(valid)                             # Load

if __name__ == "__main__":
    run()