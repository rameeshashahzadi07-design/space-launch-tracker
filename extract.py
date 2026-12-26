import time
import requests
from config import settings

def fetch_page(offset):
    """Return one page of launches, or None if it cannot be fetched."""
    # The key is sent only if .env has one
    headers = {"Authorization": f"Token {settings.api_key}"} if settings.api_key else {}
    for attempt in range(3):
        try:
            r = requests.get(settings.api_url, headers=headers, timeout=60,
                             params={"limit": settings.limit, "offset": offset})
            print("Status code:", r.status_code)
            if r.status_code == 429:  # too many requests
                print("Rate limit hit, try again in an hour")
                return None
            r.raise_for_status()  # error on other 4xx/5xx codes
            return r.json()
        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt + 1} failed: {type(e).__name__}")
            time.sleep(5)
    return None

def fetch_launches():
    results = []
    for page in range(settings.pages):
        data = fetch_page(page * settings.limit)
        if data is None:
            break
        results += data["results"]
        print(f"Fetched {len(results)} launches")
        if not data.get("next"):
            break
        time.sleep(3)
    return results