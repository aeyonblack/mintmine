from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ValidateRequest(BaseModel):
    query: str


class Post(BaseModel):
    id: str
    subreddit: str
    title: str
    text: str
    upvotes: int
    url: str
    created_at: float


class Signal(BaseModel):
    subreddit: str
    text: str
    upvotes: int
    url: str
    time_ago: str
    relevance_score: int = 0


class PainPoint(BaseModel):
    description: str
    mentions: int
    severity: str = "medium"


class Opportunity(BaseModel):
    title: str
    score: int
    mentions: int


class SourceSummary(BaseModel):
    name: str
    count: int


class Analysis(BaseModel):
    demand_signals: List[Signal] = []
    pain_points: List[PainPoint] = []
    opportunities: List[Opportunity] = []
    summary: str = ""


class ValidationResponse(BaseModel):
    query: str
    demand_score: int
    demand_label: str
    sources: List[SourceSummary]
    signals: List[Signal]
    pain_points: List[PainPoint]
    opportunities: List[Opportunity]
    summary: str
