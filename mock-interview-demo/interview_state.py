from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class InterviewStage(Enum):
    INTRODUCTION = "introduction"
    PAST_EXPERIENCE = "past_experience"
    COMPLETED = "completed"


@dataclass
class InterviewState:
    current_stage: InterviewStage = InterviewStage.INTRODUCTION
    stage_start_time: float = 0.0
    transition_triggered: bool = False

    # Stage 1 data
    candidate_name: str | None = None
    candidate_background_summary: str | None = None

    # Stage 2 data
    experience_summary: str | None = None
    projects_discussed: list[str] = field(default_factory=list)
