from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class RobloxGame(BaseModel):
    universe_id: int
    root_place_id: Optional[int] = None
    name: str
    description: str
    playing: Optional[int] = None
    thumbnail_url: Optional[str] = None
    category: Optional[str] = None
    genre: Optional[str] = None
    genre_l1: Optional[str] = None
    genre_l2: Optional[str] = None
    visits: Optional[int] = None
    max_players: Optional[int] = None
    favorites_count: Optional[int] = None
    total_up_votes: Optional[int] = None
    total_down_votes: Optional[int] = None
    roblox_url: Optional[str] = None
    observed_at: datetime


class RobloxSection(BaseModel):
    id: str
    label: str
    description: str
    available: bool
    message: str
    games: List[RobloxGame]


class RobloxDiscoveryResponse(BaseModel):
    discovery_available: bool
    message: str
    refreshed_at: Optional[datetime] = None
    sections: List[RobloxSection]
    has_more: bool = False
    next_cursor: Optional[str] = None