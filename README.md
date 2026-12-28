# Space Launch Tracker

An ETL and EDA pipeline for past rocket launches from the Launch Library 2 API.

## How it works
1. `extract.py` fetches launches page by page with requests
2. `transform.py` removes duplicates, fixes dates and handles missing values with pandas
3. `models.py` checks every record with Pydantic; bad records go to `rejected.csv`
4. `load.py` saves a CSV and a SQLite copy without duplicates
5. `app.py` shows the results in a Streamlit dashboard

## Results
- 250 launches from 24 agencies, 98.4% successful, 4 failed
- SpaceX is the most active agency
- All launches in this sample are from 2026, so years cannot be compared

## Run
1. `pip install -r requirements.txt`
2. Create a file named `.env` with these lines (the API is free, so the key stays empty):

   ```
   API_URL=https://ll.thespacedevs.com/2.2.0/launch/previous/
   API_KEY=
   PAGES=10
   LIMIT=25
   ```
3. `python pipeline.py` (the free API allows 15 requests per hour)
4. `python demo_reject.py` shows a rejected record
5. `streamlit run app.py`
