import asyncio
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query

from lib.db import db
from lib.translation import translate_games_to_arabic
from models.roblox import RobloxDiscoveryResponse, RobloxGame, RobloxSection


router = APIRouter(prefix="/roblox", tags=["roblox"])
GAMES_API = "https://games.roblox.com"
THUMBNAILS_API = "https://thumbnails.roblox.com"
CACHE_SECONDS = int(os.environ.get("ROBLOX_CACHE_SECONDS", "180"))
MAX_CANDIDATES = 50
RECOMMENDATION_SEEDS = {
    "horror": 2294168059,
    "pvp": 2619619496,
    "simulation": 1686885941,
}


def _section_shell() -> List[RobloxSection]:
    return [
        RobloxSection(id="most-played", label="الأكثر لعبًا الآن", description="الأعلى نشاطاً من مجموعة توصيات Roblox الرسمية المتاحة حالياً.", available=False, message="تعذر تكوين قائمة نشاط من توصيات Roblox حالياً.", games=[]),
        RobloxSection(id="horror", label="مابات الرعب", description="ألعاب موصى بها تحمل تصنيف Horror الرسمي من Roblox.", available=False, message="لا توجد توصيات تحمل تصنيف Horror الرسمي حالياً.", games=[]),
        RobloxSection(id="pvp", label="لاعب ضد لاعب (PvP)", description="ألعاب قتال ومواجهات وفق تصنيفات Roblox الرسمية.", available=False, message="لا توجد توصيات تحمل تصنيف قتال رسمياً حالياً.", games=[]),
        RobloxSection(id="simulation", label="مابات المحاكاة", description="ألعاب موصى بها تحمل تصنيف المحاكاة الرسمي من Roblox.", available=False, message="لا توجد توصيات تحمل تصنيف Simulation الرسمي حالياً.", games=[]),
    ]


def _empty_response() -> RobloxDiscoveryResponse:
    return RobloxDiscoveryResponse(discovery_available=False, message="تعذر الوصول إلى توصيات Roblox الرسمية؛ لم تُعرض بيانات بديلة.", sections=_section_shell())


async def _get_json(client: httpx.AsyncClient, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
    delay = 1.0
    for attempt in range(3):
        response = await client.get(url, params=params)
        if response.status_code == 429 and attempt < 2:
            retry_after = response.headers.get("retry-after")
            await asyncio.sleep(float(retry_after) if retry_after else delay)
            delay *= 2
            continue
        if response.status_code >= 400:
            raise HTTPException(status_code=502, detail="Roblox API did not return usable data")
        payload = response.json()
        if not isinstance(payload, dict):
            raise HTTPException(status_code=502, detail="Roblox API returned an unexpected response")
        return payload
    raise HTTPException(status_code=502, detail="Roblox API rate limit persisted")


def _text(value: Any) -> Optional[str]:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _display_category(detail: Dict[str, Any]) -> Optional[str]:
    return _text(detail.get("genre_l2")) or _text(detail.get("genre_l1")) or _text(detail.get("genre"))


def _category_sections(game: RobloxGame) -> List[str]:
    values = " ".join(filter(None, [game.genre, game.genre_l1, game.genre_l2])).casefold()
    sections: List[str] = []
    if "horror" in values:
        sections.append("horror")
    if "fighting" in values or "deathmatch shooter" in values:
        sections.append("pvp")
    if "simulation" in values or "simulator" in values:
        sections.append("simulation")
    return sections


async def _fetch_official_games(universe_ids: List[int]) -> List[RobloxGame]:
    if not universe_ids:
        return []
    joined_ids = ",".join(str(universe_id) for universe_id in universe_ids)
    async with httpx.AsyncClient(timeout=12.0) as client:
        details_payload, thumbnails_payload, icons_payload, votes_payload = await asyncio.gather(
            _get_json(client, f"{GAMES_API}/v1/games", {"universeIds": joined_ids}),
            _get_json(client, f"{THUMBNAILS_API}/v1/games/multiget/thumbnails", {"universeIds": joined_ids, "size": "768x432", "format": "Webp"}),
            _get_json(client, f"{THUMBNAILS_API}/v1/games/icons", {"universeIds": joined_ids, "size": "420x420", "format": "Webp", "isCircular": "false"}),
            _get_json(client, f"{GAMES_API}/v1/games/votes", {"universeIds": joined_ids}),
        )

    details = {int(item["id"]): item for item in details_payload.get("data", []) if item.get("id")}
    votes = {int(item["id"]): item for item in votes_payload.get("data", []) if item.get("id")}
    thumbnails: Dict[int, str] = {}
    for item in thumbnails_payload.get("data", []):
        universe_id = item.get("universeId")
        images = item.get("thumbnails") or []
        if universe_id and images and images[0].get("imageUrl"):
            thumbnails[int(universe_id)] = images[0]["imageUrl"]
    icons = {int(item["targetId"]): item["imageUrl"] for item in icons_payload.get("data", []) if item.get("targetId") and item.get("imageUrl")}
    observed_at = datetime.now(timezone.utc)
    games: List[RobloxGame] = []
    for universe_id in universe_ids:
        detail = details.get(universe_id)
        if not detail or detail.get("isContentRestricted"):
            continue
        root_place_id = detail.get("rootPlaceId")
        canonical_path = _text(detail.get("canonicalUrlPath"))
        roblox_url = f"https://www.roblox.com{canonical_path}" if canonical_path else (f"https://www.roblox.com/games/{root_place_id}" if root_place_id else None)
        game_votes = votes.get(universe_id, {})
        game = RobloxGame(
            universe_id=universe_id,
            root_place_id=root_place_id,
            name=str(detail.get("name") or ""),
            description=str(detail.get("description") or ""),
            playing=detail.get("playing"),
            thumbnail_url=thumbnails.get(universe_id) or icons.get(universe_id),
            category=_display_category(detail),
            genre=_text(detail.get("genre")),
            genre_l1=_text(detail.get("genre_l1")),
            genre_l2=_text(detail.get("genre_l2")),
            visits=detail.get("visits"),
            max_players=detail.get("maxPlayers"),
            favorites_count=detail.get("favoritedCount"),
            total_up_votes=game_votes.get("upVotes"),
            total_down_votes=game_votes.get("downVotes"),
            roblox_url=roblox_url,
            observed_at=observed_at,
        )
        await db.roblox_games.replace_one({"universe_id": universe_id}, game.model_dump(mode="python"), upsert=True)
        games.append(game)
    return games


async def _fetch_recommendation_ids(client: httpx.AsyncClient, seed_universe_id: int) -> List[int]:
    payload = await _get_json(client, f"{GAMES_API}/v1/games/recommendations/game/{seed_universe_id}", {"MaxRows": "20", "IsTruncatedResultsEnabled": "true"})
    return [int(item["universeId"]) for item in payload.get("games", []) if item.get("universeId") and not item.get("isSponsored")][:20]


async def _discover_recommended_ids() -> List[int]:
    seed_ids = list(RECOMMENDATION_SEEDS.values())
    async with httpx.AsyncClient(timeout=12.0) as client:
        first_wave = await asyncio.gather(*(_fetch_recommendation_ids(client, seed_id) for seed_id in seed_ids), return_exceptions=True)
        first_ids = list(dict.fromkeys(item for result in first_wave if isinstance(result, list) for item in result if item not in seed_ids))
        expansion_seeds = first_ids[:12]
        second_wave = await asyncio.gather(*(_fetch_recommendation_ids(client, seed_id) for seed_id in expansion_seeds), return_exceptions=True)
    expanded = first_ids + [item for result in second_wave if isinstance(result, list) for item in result]
    return [item for item in dict.fromkeys(expanded) if item not in seed_ids][:MAX_CANDIDATES]


async def _read_cached_games(universe_ids: List[int]) -> List[RobloxGame]:
    cutoff = datetime.now(timezone.utc).timestamp() - CACHE_SECONDS
    documents = await db.roblox_games.find({"universe_id": {"$in": universe_ids}}).to_list(MAX_CANDIDATES)
    cached: List[RobloxGame] = []
    for document in documents:
        observed_at = document.get("observed_at")
        if isinstance(observed_at, datetime):
            if observed_at.tzinfo is None:
                observed_at = observed_at.replace(tzinfo=timezone.utc)
            if observed_at.timestamp() >= cutoff and document.get("thumbnail_url"):
                cached.append(RobloxGame(**{**document, "observed_at": observed_at}))
    return cached


async def _load_games(universe_ids: List[int]) -> List[RobloxGame]:
    cached = await _read_cached_games(universe_ids)
    cached_ids = {game.universe_id for game in cached}
    missing_ids = [universe_id for universe_id in universe_ids if universe_id not in cached_ids]
    fresh = cached + (await _fetch_official_games(missing_ids) if missing_ids else [])
    by_id = {game.universe_id: game for game in fresh}
    return [by_id[universe_id] for universe_id in universe_ids if universe_id in by_id]


async def _response_for_games(games: List[RobloxGame]) -> RobloxDiscoveryResponse:
    sections = _section_shell()
    section_by_id = {section.id: section for section in sections}
    eligible = [game for game in games if game.name and game.thumbnail_url and game.roblox_url]
    section_by_id["most-played"].games = sorted(eligible, key=lambda game: game.playing or 0, reverse=True)[:20]
    for game in eligible:
        for section_id in _category_sections(game):
            if len(section_by_id[section_id].games) < 20:
                section_by_id[section_id].games.append(game)
    for section in sections:
        section.games.sort(key=lambda game: game.playing or 0, reverse=True)
        if section.games:
            section.available = True
            section.message = "بيانات رسمية محدثة من Roblox."
    displayed_by_id = {
        game.universe_id: game
        for section in sections
        for game in section.games
    }
    translated_games = await translate_games_to_arabic(list(displayed_by_id.values()))
    translated_by_id = {game.universe_id: game for game in translated_games}
    for section in sections:
        section.games = [translated_by_id.get(game.universe_id, game) for game in section.games]
    has_games = any(section.games for section in sections)
    return RobloxDiscoveryResponse(
        discovery_available=has_games,
        message="تم التحديث من Roblox؛ أعداد اللاعبين لقطة وقت الطلب." if has_games else "لم تُرجع توصيات Roblox ألعاباً قابلة للعرض حالياً.",
        refreshed_at=max((game.observed_at for game in games), default=None),
        sections=sections,
    )


@router.get("/games", response_model=RobloxDiscoveryResponse)
async def get_roblox_games(universe_ids: Optional[str] = Query(default=None)) -> RobloxDiscoveryResponse:
    if universe_ids:
        try:
            requested_ids = [int(value.strip()) for value in universe_ids.split(",") if value.strip()]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="universe_ids must contain integers") from exc
    else:
        requested_ids = await _discover_recommended_ids()
    requested_ids = list(dict.fromkeys(requested_ids))
    if not requested_ids:
        return _empty_response()
    if len(requested_ids) > MAX_CANDIDATES:
        raise HTTPException(status_code=400, detail=f"universe_ids must contain 1 to {MAX_CANDIDATES} IDs")
    return await _response_for_games(await _load_games(requested_ids))


@router.get("/games/{universe_id}", response_model=RobloxGame)
async def get_roblox_game(universe_id: int) -> RobloxGame:
    games = await _load_games([universe_id])
    if not games:
        raise HTTPException(status_code=404, detail="Roblox game not found or restricted")
    return (await translate_games_to_arabic(games))[0]