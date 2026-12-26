from datetime import datetime
from pydantic import BaseModel, Field

class Launch(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=3)
    status: str = Field(min_length=1)
    agency: str = Field(min_length=2)
    agency_type: str = "Unknown"
    # the space age began in 1957, so earlier dates are wrong
    net: datetime = Field(ge=datetime.fromisoformat("1957-01-01T00:00:00+00:00"))
    fail_reason: str = ""
    mission_type: str = "Unknown"