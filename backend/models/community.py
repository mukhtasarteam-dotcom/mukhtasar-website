from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class RatingInput(BaseModel):
    stars: int = Field(ge=1, le=5)


class RatingSummary(BaseModel):
    average: float
    count: int
    user_rating: Optional[int] = None


class CommentCreate(BaseModel):
    text: str = Field(min_length=3, max_length=600)
    website: str = Field(default="", max_length=0)


class Comment(BaseModel):
    id: str
    universe_id: int
    anonymous_name: str
    text: str
    status: Literal["published", "hidden"]
    report_count: int = 0
    created_at: datetime


class ReportCreate(BaseModel):
    reason: Literal["spam", "offensive", "misleading", "other"]
    details: str = Field(default="", max_length=300)


class Report(BaseModel):
    id: str
    comment_id: str
    universe_id: int
    reason: str
    details: str
    status: Literal["open", "resolved", "dismissed"]
    created_at: datetime


class CommunityResponse(BaseModel):
    rating: RatingSummary
    comments: list[Comment]