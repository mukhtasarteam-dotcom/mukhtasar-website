import asyncio
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query

from lib.db import db
from models.roblox import RobloxDiscoveryResponse, RobloxGame, RobloxSection


router = APIRouter(prefix="/roblox", tags=["roblox"])

GAMES_API = "https://games.roblox.com"
THUMBNAILS_API = "https://thumbnails.roblox.com"
CACHE_SECONDS = int(os.environ.get("ROBLOX_CACHE_SECONDS", "180"))


def _section_shell() -> List[RobloxSection]:
    return [
        RobloxSection(
            id="trending",
            label="الأكثر شيوعاً",
            description="لا يوجد حالياً مصدر رسمي موثق لقائمة Trending العامة.",
            available=False,
            message="Roblox لا يوفر واجهة عامة موثقة لاكتشاف الألعاب الأكثر شيوعاً تلقائياً.",
            games=[],
        ),
        RobloxSection(
            id="horror",
            label="ألعاب الرعب والإثارة",
            description="تظهر الألعاب فقط عندما يرسل Roblox تصنيف Horror رسمياً.",
            available=False,
            message="لا توجد نتائج رسمية مصنفة Horror من مصدر اكتشاف عام حالياً.",
            games=[],
        ),
        RobloxSection(
            id="pvp",
            label="ألعاب القتال والـ PvP",
            description="تظهر الألعاب فقط عندما يرسل Roblox تصنيفاً رسمياً مطابقاً.",
            available=False,
            message="لا توجد نتائج رسمية مصنفة PvP من مصدر اكتشاف عام حالياً.",
            games=[],
        ),
    ]


def _empty_response() -> RobloxDiscoveryResponse:
    return RobloxDiscoveryResponse(
        discovery_available=False,
        message="مصدر اكتشاف الألعاب الرسمي من Roblox غير متاح حالياً؛ لم يتم عرض بيانات تجريبية.",
        sections=_section_shell(),
    )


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


def _official_category(detail: Dict[str, Any]) -> Optional[str]:
    for key in ("genre_l2", "genre_l1", "genre"):
        value = detail.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _section_id(game: RobloxGame) -> Optional[str]:
    if not game.category:
        return None
    category = game.category.casefold()
    if "horror" in category:
        return "horror"
    if "fighting" in category or category == "pvp":
        return "pvp"
    return None


async def _fetch_official_games(universe_ids: List[int]) -> List[RobloxGame]:
    joined_ids = ",".join(str(universe_id) for universe_id in universe_ids)
    async with httpx.AsyncClient(timeout=10.0) as client:
        details_payload = await _get_json(
            client,
            f"{GAMES_API}/v1/games",
            {"universeIds": joined_ids},
        )
        thumbnails_payload = await _get_json(
            client,
            f"{THUMBNAILS_API}/v1/games/multiget/thumbnails",
            {"universeIds": joined_ids, "size": "768x432", "format": "Webp"},
        )
        icons_payload = await _get_json(
            client,
            f"{THUMBNAILS_API}/v1/games/icons",
            {"universeIds": joined_ids, "size": "420x420", "format": "Webp", "isCircular": "false"},
        )

    details = {int(item["id"]): item for item in details_payload.get("data", []) if item.get("id")}
    thumbnails: Dict[int, str] = {}
    for item in thumbnails_payload.get("data", []):
        universe_id = item.get("universeId")
        game_thumbnails = item.get("thumbnails") or []
        if universe_id and game_thumbnails and game_thumbnails[0].get("imageUrl"):
            thumbnails[int(universe_id)] = game_thumbnails[0]["imageUrl"]
    icons = {
        int(item["targetId"]): item.get("imageUrl")
        for item in icons_payload.get("data", [])
        if item.get("targetId") and item.get("imageUrl")
    }
    observed_at = datetime.now(timezone.utc)
    games: List[RobloxGame] = []
    for universe_id in universe_ids:
        detail = details.get(universe_id)
        if not detail or detail.get("isContentRestricted"):
            continue
        root_place_id = detail.get("rootPlaceId")
        canonical_path = detail.get("canonicalUrlPath")
        roblox_url = f"https://www.roblox.com{canonical_path}" if canonical_path else None
        if not roblox_url and root_place_id:
            roblox_url = f"https://www.roblox.com/games/{root_place_id}"
        game = RobloxGame(
            universe_id=universe_id,
            root_place_id=root_place_id,
            name=str(detail.get("name") or ""),
            description=str(detail.get("description") or ""),
            playing=detail.get("playing"),
            thumbnail_url=thumbnails.get(universe_id) or icons.get(universe_id),
            category=_official_category(detail),
            favorites_count=detail.get("favoritedCount"),
            total_up_votes=detail.get("totalUpVotes"),
            total_down_votes=detail.get("totalDownVotes"),
            roblox_url=roblox_url,
            observed_at=observed_at,
        )
        await db.roblox_games.replace_one(
            {"universe_id": universe_id},
            game.model_dump(mode="python"),
            upsert=True,
        )
        games.append(game)
    return games


async def _read_cached_games(universe_ids: List[int]) -> List[RobloxGame]:
    cutoff = datetime.now(timezone.utc).timestamp() - CACHE_SECONDS
    documents = await db.roblox_games.find({"universe_id": {"$in": universe_ids}}).to_list(50)
    cached: List[RobloxGame] = []
    for document in documents:
        observed_at = document.get("observed_at")
        if isinstance(observed_at, datetime):
            if observed_at.tzinfo is None:
                observed_at = observed_at.replace(tzinfo=timezone.utc)
            if observed_at.timestamp() >= cutoff and document.get("thumbnail_url"):
                cached.append(RobloxGame(**{**document, "observed_at": observed_at}))
    return cached


def _response_for_games(games: List[RobloxGame]) -> RobloxDiscoveryResponse:
    sections = _section_shell()
    section_by_id = {section.id: section for section in sections}
    for game in games:
        section_id = _section_id(game)
        if section_id:
            section_by_id[section_id].games.append(game)
    for section in sections:
        if section.games:
            section.available = True
            section.message = "تم جلب الألعاب من Roblox وفق التصنيف الرسمي المرسل."
    return RobloxDiscoveryResponse(
        discovery_available=any(section.games for section in sections),
        message=(
            "تم جلب البيانات من Roblox مباشرة؛ أعداد اللاعبين لقطة وقت التحديث."
            if any(section.games for section in sections)
            else "تم جلب بيانات Roblox، لكن لم يرسل المصدر تصنيفاً مطابقاً للأقسام الحالية."
        ),
        refreshed_at=max((game.observed_at for game in games), default=None),
        sections=sections,
    )


@router.get("/games", response_model=RobloxDiscoveryResponse)
async def get_roblox_games(
    universe_ids: Optional[str] = Query(default=None, description="Optional official universe IDs supplied by a discovery provider"),
) -> RobloxDiscoveryResponse:
    if not universe_ids:
        return _empty_response()
    try:
        requested_ids = [int(value.strip()) for value in universe_ids.split(",") if value.strip()]
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="universe_ids must contain integers") from exc
    requested_ids = list(dict.fromkeys(requested_ids))
    if not requested_ids or len(requested_ids) > 50:
        raise HTTPException(status_code=400, detail="universe_ids must contain 1 to 50 IDs")

    cached = await _read_cached_games(requested_ids)
    cached_ids = {game.universe_id for game in cached}
    missing_ids = [universe_id for universe_id in requested_ids if universe_id not in cached_ids]
    fresh = cached + (await _fetch_official_games(missing_ids) if missing_ids else [])
    games_by_id = {game.universe_id: game for game in fresh}
    return _response_for_games([games_by_id[universe_id] for universe_id in requested_ids if universe_id in games_by_id])