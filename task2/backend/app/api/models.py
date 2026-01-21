from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field


class DailyTelemetry(BaseModel):
    event_date: date
    prosthesis_id: str
    events: int
    error_events: int
    avg_response_ms: float
    p95_response_ms: float
    avg_battery_level: float

class ReportResponse(BaseModel):
    customer_id: str
    full_name: str
    country: str
    details: List[DailyTelemetry]

class AuthenticatedUser(BaseModel):
    userid: str = Field(..., description="Business user id (customer_id)")
    username: str
    email: Optional[str]
    roles: List[str]
    subject: str 