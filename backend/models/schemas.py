from pydantic import BaseModel
from typing import List, Optional

class JDInput(BaseModel):
    text: str

class CandidateResult(BaseModel):
    filename: str
    match_score: float
    skills: List[str]
    missing_skills: List[str]
    summary: str
    rank: int
    experience_years: float = 0.0
    quality_score: int = 0
    quality_feedback: List[str] = []

class MatchRequest(BaseModel):
    weights: Optional[dict] = None

class MatchResponse(BaseModel):
    results: List[CandidateResult]
