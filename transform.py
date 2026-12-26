import pandas as pd

def clean(raw):
    """Flatten the API records and clean them, printing row counts."""
    rows = []
    for x in raw:
        provider = x.get("launch_service_provider") or {}
        rows.append({
            "id": x.get("id"),
            "name": x.get("name"),
            "status": (x.get("status") or {}).get("name"),
            "agency": provider.get("name"),
            "agency_type": provider.get("type"),
            "net": x.get("net"),
            "fail_reason": x.get("failreason"),
            "mission_type": (x.get("mission") or {}).get("type"),
        })
    df = pd.DataFrame(rows)
    print("Rows before cleaning:", len(df))

    # 1. Duplicates: pages can overlap if a new launch is added mid-run
    df = df.drop_duplicates(subset="id")
    print("After removing duplicates:", len(df))

    # 2. Types: text to UTC datetime, bad dates become missing (NaT)
    df["net"] = pd.to_datetime(df["net"], utc=True, errors="coerce")

    # 3. Missing values: drop rows without essential fields
    df = df.dropna(subset=["id", "name", "status", "agency", "net"])
    print("After dropping missing essentials:", len(df))

    # 4. Fill optional fields so they are still usable
    return df.fillna({"agency_type": "Unknown", "mission_type": "Unknown",
                      "fail_reason": ""})