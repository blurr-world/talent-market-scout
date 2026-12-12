
from typing import TypedDict, Literal
from pydantic import BaseModel, Field


class Intake(BaseModel):
    role: str = ""
    location: str = ""
    country: str = ""
    details: str = ""
    questions: list[str] = Field(
        default_factory=list, max_length=3
    )


class Plan(BaseModel):
    titles: list[str] = Field(min_length=1, max_length=4)
    days: int = Field(default=30, ge=7, le=90)
    target: int = Field(default=60, ge=10, le=300)


class PostingAnalysis(BaseModel):
    id: str
    relevant: bool
    skills: list[str] = Field(default_factory=list)


class Batch(BaseModel):
    postings: list[PostingAnalysis]


class Insight(BaseModel):
    finding: str
    confidence: Literal["High", "Medium", "Low"]
    evidence_count: int = Field(ge=0)


class Brief(BaseModel):
    summary: str
    insights: list[Insight]
    suggested_title: str
    top_skills: list[str]
    salary_band: str
    outlook: Literal[
        "Favourable", "Competitive", "Hard to fill"
    ]
    outlook_reason: str
    run_notes: list[str]


class State(TypedDict, total=False):
    request: str
    intake: dict
    questions: list[dict]
    clarifications: int
    plan: dict
    query_history: list[dict]
    retries: int
    postings: list[dict]
    assessed: dict
    errors: list[str]
    metrics: dict
    brief: dict
