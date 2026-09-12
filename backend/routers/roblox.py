import asyncio
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query

from lib.db import db
from lib.security import token_hash
from lib.translation import translate_games_to_arabic
from models.roblox import RobloxDiscoveryResponse, RobloxGame, RobloxSection


router = APIRouter(prefix="/roblox", tags=["roblox"])
GAMES_API = "https://games.roblox.com"
THUMBNAILS_API = "https://thumbnails.roblox.com"
CACHE_SECONDS = int(os.environ.get("ROBLOX_CACHE_SECONDS", "180"))
RECOMMENDATION_SEEDS = {
    "horror": 2294168059,
    "pvp": 2619619496,
    "simulation": 1686885941,
}
DISCOVERY_STEPS_PER_REQUEST = 3
DISCOVERY_SESSION_TTL_MINUTES = 30
MOST_PLAYED_MIN_ACTIVE_PLAYERS = 1000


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


async def _fetch_official_games_batch(universe_ids: List[int]) -> List[RobloxGame]:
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


async def _fetch_official_games(universe_ids: List[int]) -> List[RobloxGame]:
    batches = [universe_ids[index : index + 50] for index in range(0, len(universe_ids), 50)]
    results = await asyncio.gather(*(_fetch_official_games_batch(batch) for batch in batches))
    return [game for batch in results for game in batch]


async def _fetch_recommendation_page(
    client: httpx.AsyncClient,
    seed_universe_id: int,
    pagination_key: str,
) -> tuple[List[int], Optional[str]]:
    params: Dict[str, Any] = {"MaxRows": "20", "IsTruncatedResultsEnabled": "true"}
    if pagination_key:
        params["PaginationKey"] = pagination_key
    payload = await _get_json(client, f"{GAMES_API}/v1/games/recommendations/game/{seed_universe_id}", params)
    ids = [int(item["universeId"]) for item in payload.get("games", []) if item.get("universeId") and not item.get("isSponsored")]
    return ids, _text(payload.get("nextPaginationKey"))


async def _discover_recommended_page(cursor: Optional[str]) -> tuple[List[int], Optional[str], bool]:
    now = datetime.now(timezone.utc)
    seed_ids = list(RECOMMENDATION_SEEDS.values())
    if cursor:
        session = await db.roblox_discovery_sessions.find_one(
            {"token_hash": token_hash(cursor), "expires_at": {"$gt": now}}
        )
        if not session:
            raise HTTPException(status_code=400, detail="Invalid or expired discovery cursor")
        raw_cursor = cursor
        queue = list(session.get("queue", []))
        seen = {int(value) for value in session.get("seen", [])}
    else:
        raw_cursor = secrets.token_urlsafe(24)
        queue = [{"seed_id": seed_id, "pagination_key": ""} for seed_id in seed_ids]
        seen = set(seed_ids)

    steps = queue[:DISCOVERY_STEPS_PER_REQUEST]
    remaining_queue = queue[DISCOVERY_STEPS_PER_REQUEST:]
    async with httpx.AsyncClient(timeout=12.0) as client:
        results = await asyncio.gather(
            *(
                _fetch_recommendation_page(client, int(step["seed_id"]), str(step.get("pagination_key") or ""))
                for step in steps
            ),
            return_exceptions=True,
        )
    discovered: List[int] = []
    successful = 0
    for step, result in zip(steps, results):
        if isinstance(result, Exception):
            remaining_queue.append(step)
            continue
        successful += 1
        ids, next_key = result
        new_ids = [universe_id for universe_id in ids if universe_id not in seen]
        for universe_id in new_ids:
            seen.add(universe_id)
            discovered.append(universe_id)
            remaining_queue.append({"seed_id": universe_id, "pagination_key": ""})
        if next_key and new_ids:
            remaining_queue.append({"seed_id": int(step["seed_id"]), "pagination_key": next_key})
    if steps and successful == 0:
        raise HTTPException(status_code=502, detail="Roblox recommendations are temporarily unavailable")
    has_more = bool(remaining_queue)
    if has_more:
        await db.roblox_discovery_sessions.replace_one(
            {"token_hash": token_hash(raw_cursor)},
            {
                "token_hash": token_hash(raw_cursor),
                "queue": remaining_queue,
                "seen": list(seen),
                "updated_at": now,
                "expires_at": now + timedelta(minutes=DISCOVERY_SESSION_TTL_MINUTES),
            },
            upsert=True,
        )
    elif cursor:
        await db.roblox_discovery_sessions.delete_one({"token_hash": token_hash(raw_cursor)})
    return discovered, (raw_cursor if has_more else None), has_more


async def _read_cached_games(universe_ids: List[int]) -> List[RobloxGame]:
    cutoff = datetime.now(timezone.utc).timestamp() - CACHE_SECONDS
    documents = await db.roblox_games.find({"universe_id": {"$in": universe_ids}}).to_list(len(universe_ids))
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


async def _response_for_games(
    games: List[RobloxGame],
    next_cursor: Optional[str] = None,
    has_more: bool = False,
) -> RobloxDiscoveryResponse:
    sections = _section_shell()
    section_by_id = {section.id: section for section in sections}
    eligible = [game for game in games if game.name and game.thumbnail_url and game.roblox_url]
    section_by_id["most-played"].games = sorted(
        [
            game
            for game in eligible
            if game.playing is not None and game.playing > MOST_PLAYED_MIN_ACTIVE_PLAYERS
        ],
        key=lambda game: game.playing or 0,
        reverse=True,
    )
    for game in eligible:
        for section_id in _category_sections(game):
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
        has_more=has_more,
        next_cursor=next_cursor,
    )


@router.get("/games", response_model=RobloxDiscoveryResponse)
async def get_roblox_games(
    universe_ids: Optional[str] = Query(default=None),
    cursor: Optional[str] = Query(default=None),
) -> RobloxDiscoveryResponse:
    if universe_ids and cursor:
        raise HTTPException(status_code=400, detail="Use universe_ids or cursor, not both")
    if universe_ids:
        try:
            requested_ids = [int(value.strip()) for value in universe_ids.split(",") if value.strip()]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="universe_ids must contain integers") from exc
        next_cursor = None
        has_more = False
    else:
        requested_ids, next_cursor, has_more = await _discover_recommended_page(cursor)
    requested_ids = list(dict.fromkeys(requested_ids))
    if not requested_ids:
        if universe_ids:
            return _empty_response()
        return await _response_for_games([], next_cursor, has_more)
    return await _response_for_games(await _load_games(requested_ids), next_cursor, has_more)


@router.get("/games/{universe_id}", response_model=RobloxGame)
async def get_roblox_game(universe_id: int) -> RobloxGame:
    games = await _load_games([universe_id])
    if not games:
        raise HTTPException(status_code=404, detail="Roblox game not found or restricted")
    return (await translate_games_to_arabic(games))[0]