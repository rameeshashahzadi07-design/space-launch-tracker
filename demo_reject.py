# a made-up bad record, to show a constraint rejecting it
from pipeline import validate
import pandas as pd

test = pd.DataFrame([{"id": "test-1", "name": "Test launch", "status": "Unknown",
                      "agency": "Test agency", "net": "1900-01-01T00:00:00Z"}])
print(validate(test)[1][0])