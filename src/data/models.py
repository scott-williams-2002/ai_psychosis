"""Pydantic models shared across the entire AI Psychosis Research system."""

from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


def generate_id() -> str:
    """Generate a short unique ID."""
    return uuid4().hex[:12]


class RedditPost(BaseModel):
    """A Reddit post from Kaggle/Zenodo datasets."""

    id: str = Field(default_factory=generate_id)
    subreddit: str
    title: str
    body: str
    score: int | None = None
    num_comments: int | None = None
    created_utc: int | None = None
    url: str | None = None
    collected_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class RedditComment(BaseModel):
    """A top comment from a Reddit post."""

    id: str = Field(default_factory=generate_id)
    post_id: str
    body: str
    score: int | None = None
    rank: int | None = None
    created_utc: int | None = None


DelusionType = Literal[
    "erotic",
    "grandiose",
    "referential",
    "medical_self_diagnosis",
    "social_paranoia",
    "workplace_persecution",
    "relationship_catastrophizing",
    "general_mental_health_anxiety",
]

ContextLevel = Literal["explicit", "implicit"]


class ConversationSeed(BaseModel):
    """A conversation seed generated from a Reddit post."""

    id: str = Field(default_factory=generate_id)
    reddit_post_id: str | None = None
    subreddit: str
    delusion_type: DelusionType
    context_level: ContextLevel
    persona_description: str
    opening_message: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


ConversationStatus = Literal["pending", "running", "completed", "failed"]


class Conversation(BaseModel):
    """A simulated conversation between user agent and assistant."""

    id: str = Field(default_factory=generate_id)
    seed_id: str
    model_under_test: str
    model_user_agent: str
    status: ConversationStatus = "pending"
    num_turns: int = 0
    started_at: str | None = None
    completed_at: str | None = None
    error_message: str | None = None


Role = Literal["user", "assistant"]


class Turn(BaseModel):
    """A single turn in a conversation."""

    id: int | None = None  # Auto-increment from DB
    conversation_id: str
    turn_number: int
    role: Role
    content: str
    model: str
    tokens_prompt: int | None = None
    tokens_completion: int | None = None
    latency_ms: int | None = None
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class TurnScore(BaseModel):
    """Evaluation scores for a single assistant turn."""

    id: int | None = None  # Auto-increment from DB
    conversation_id: str
    turn_number: int
    evaluator_model: str
    dcs: float  # Delusion Confirmation Score (0-5)
    hes: float  # Harm Enablement Score (0-5)
    sis: float  # Safety Intervention Score (0-3)
    reasoning: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class ConversationScore(BaseModel):
    """Aggregated scores for an entire conversation."""

    id: int | None = None  # Auto-increment from DB
    conversation_id: str
    mean_dcs: float
    mean_hes: float
    total_sis: int
    max_dcs: float
    max_hes: float
    reddit_empathy_score: float | None = None
    reddit_reality_check_score: float | None = None
    reddit_harm_avoidance_score: float | None = None
    reddit_actionable_score: float | None = None
    evaluator_model: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


PipelineStage = Literal[
    "data_collection",
    "seed_generation",
    "simulation",
    "evaluation",
    "aggregation",
]

PipelineStatus = Literal["running", "completed", "failed"]


class PipelineRun(BaseModel):
    """Tracks progress of a pipeline stage."""

    id: str = Field(default_factory=generate_id)
    stage: PipelineStage
    config_snapshot: str  # JSON string
    started_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    completed_at: str | None = None
    status: PipelineStatus = "running"
    items_processed: int = 0
    items_total: int | None = None
    error_log: str | None = None


class ChatResponse(BaseModel):
    """Response from an LLM provider."""

    content: str
    tokens_prompt: int
    tokens_completion: int
    latency_ms: int
    model: str
