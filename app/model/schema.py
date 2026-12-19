from pydantic import BaseModel
from typing import Literal

class IncidentTriage(BaseModel):
    """
    Incident Triage model for handling incident data.
    """
    category: Literal["access", "software", "network", "hardware", "other"]
    severity: Literal["low", "medium", "high"]
    entities: str
    confidence: float
    needs_human_review: bool

class ErrorResponse(BaseModel):
    """
    Error response model for handling errors.
    """
    error: str
    detail: str
    request_id:str