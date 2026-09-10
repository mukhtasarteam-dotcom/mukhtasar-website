import asyncio
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from emergentintegrations.llm.chat import LlmChat, StreamDone, TextDelta, UserMessage

from lib.db import db
from models.roblox import RobloxGame


MODEL_PROVIDER = "gemini"
MODEL_NAME = "gemini-3-flash-preview"
BATCH_SIZE = 6


def _source_hash(game: RobloxGame) -> str:
    source = f"{game.name}\0{game.description}".encode("utf-8")
    return hashlib.sha256(source).hexdigest()


def _parse_json_object(text: str) -> Dict[str, Any]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("Translation model did not return a JSON object")
    payload = json.loads(text[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError("Translation payload must be an object")
    return payload


async def _translate_batch(games: List[RobloxGame]) -> Dict[int, Dict[str, str]]:
    chat = LlmChat(
        api_key=os.environ["EMERGENT_LLM_KEY"],
        session_id=f"roblox-arabic-translation-{uuid.uuid4()}",
        system_message=(
            "أنت مترجم ألعاب محترف لمنصة عربية. أعد JSON فقط دون Markdown. "
            "عرّب اسم كل لعبة صوتياً إلى العربية ولا تترجم معناه؛ حوّل الكلمات اللاتينية القابلة للنطق إلى حروف عربية، "
            "مع إبقاء الأرقام والرموز التعبيرية. ترجم الوصف كاملاً إلى عربية طبيعية وواضحة، مع الحفاظ على الأسطر والرموز "
            "والمعنى وعدم إضافة معلومات غير موجودة. لا تغيّر universe_id. "
            "صيغة الإخراج: {\"translations\":[{\"universe_id\":123,\"name_ar\":\"...\",\"description_ar\":\"...\"}]}"
        ),
    ).with_model(MODEL_PROVIDER, MODEL_NAME)
    source_items = [
        {"universe_id": game.universe_id, "name": game.name, "description": game.description}
        for game in games
    ]
    message = UserMessage(text="ترجم العناصر التالية وفق التعليمات:\n" + json.dumps(source_items, ensure_ascii=False))
    chunks: List[str] = []
    async for event in chat.stream_message(message):
        if isinstance(event, TextDelta):
            chunks.append(event.content)
        elif isinstance(event, StreamDone):
            break
    payload = _parse_json_object("".join(chunks))
    translations: Dict[int, Dict[str, str]] = {}
    expected_ids = {game.universe_id for game in games}
    for item in payload.get("translations", []):
        if not isinstance(item, dict):
            continue
        universe_id = item.get("universe_id")
        name_ar = item.get("name_ar")
        description_ar = item.get("description_ar")
        if universe_id in expected_ids and isinstance(name_ar, str) and name_ar.strip() and isinstance(description_ar, str):
            translations[int(universe_id)] = {
                "name_ar": name_ar.strip(),
                "description_ar": description_ar.strip(),
            }
    return translations


async def translate_games_to_arabic(games: List[RobloxGame]) -> List[RobloxGame]:
    if not games:
        return []
    unique_games = {game.universe_id: game for game in games}
    documents = await db.roblox_translations.find(
        {"universe_id": {"$in": list(unique_games)}}
    ).to_list(len(unique_games))
    cached_by_id = {int(document["universe_id"]): document for document in documents}
    resolved: Dict[int, Dict[str, str]] = {}
    missing: List[RobloxGame] = []
    for universe_id, game in unique_games.items():
        cached = cached_by_id.get(universe_id)
        if cached and cached.get("source_hash") == _source_hash(game):
            resolved[universe_id] = {
                "name_ar": cached["name_ar"],
                "description_ar": cached["description_ar"],
            }
        else:
            missing.append(game)

    if missing:
        batches = [missing[index : index + BATCH_SIZE] for index in range(0, len(missing), BATCH_SIZE)]
        semaphore = asyncio.Semaphore(3)

        async def run_batch(batch: List[RobloxGame]) -> Dict[int, Dict[str, str]]:
            async with semaphore:
                return await _translate_batch(batch)

        results = await asyncio.gather(*(run_batch(batch) for batch in batches), return_exceptions=True)
        now = datetime.now(timezone.utc)
        for result in results:
            if isinstance(result, Exception):
                continue
            for universe_id, translation in result.items():
                game = unique_games[universe_id]
                document = {
                    "universe_id": universe_id,
                    "source_hash": _source_hash(game),
                    **translation,
                    "updated_at": now,
                    "model": MODEL_NAME,
                }
                await db.roblox_translations.replace_one({"universe_id": universe_id}, document, upsert=True)
                resolved[universe_id] = translation

    for universe_id, game in unique_games.items():
        if universe_id not in resolved:
            stale = cached_by_id.get(universe_id)
            if stale and stale.get("name_ar") is not None and stale.get("description_ar") is not None:
                resolved[universe_id] = {
                    "name_ar": stale["name_ar"],
                    "description_ar": stale["description_ar"],
                }

    return [
        game.model_copy(
            update={
                "name": resolved[game.universe_id]["name_ar"],
                "description": resolved[game.universe_id]["description_ar"],
            }
        )
        if game.universe_id in resolved
        else game
        for game in games
    ]