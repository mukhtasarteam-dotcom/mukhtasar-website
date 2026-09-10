from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, HttpUrl


class NewsCreate(BaseModel):
    title: str = Field(min_length=3, max_length=140)
    content: str = Field(min_length=20, max_length=20000)
    image_url: Optional[str] = None
    publication_date: datetime
    published: bool = False


class NewsUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=140)
    content: Optional[str] = Field(default=None, min_length=20, max_length=20000)
    image_url: Optional[str] = None
    publication_date: Optional[datetime] = None
    published: Optional[bool] = None


class NewsArticle(BaseModel):
    id: str
    title: str
    content: str
    image_url: Optional[str] = None
    publication_date: datetime
    published: bool
    created_at: datetime
    updated_at: datetime


class UploadInput(BaseModel):
    filename: str = Field(min_length=1, max_length=180)
    content_type: Literal["image/jpeg", "image/png", "image/webp"]
    data_base64: str = Field(min_length=16)


class UploadResult(BaseModel):
    id: str
    url: str


class ManualContentCreate(BaseModel):
    kind: Literal["manual", "creator", "featured", "promoted"]
    title: str = Field(min_length=2, max_length=140)
    notes: str = Field(default="", max_length=2000)
    enabled: bool = False


class ManualContent(ManualContentCreate):
    id: str
    created_at: datetime
    updated_at: datetime