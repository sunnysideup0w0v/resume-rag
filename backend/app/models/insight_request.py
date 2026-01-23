# app/models/insight_request.py
from pydantic import BaseModel
from typing import Optional

class InsightRequest(BaseModel):
    q: str
    session_id: Optional[str] = None
