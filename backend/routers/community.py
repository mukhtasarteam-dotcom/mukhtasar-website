import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response

from lib.db import db
from lib.security import ANON_COOKIE, get_admin_session, request_fingerprint, set_visitor_cookie
from models.community import Comment, CommentCreate, CommunityResponse, RatingInput, RatingSummary, Report, ReportCreate


router = APIRouter(tags=["community"])
BLOCKED_TERMS = {"كسم", "قحبة", "porn", "nazi", "fuck"}


def _visitor(request: Request, response: Response, visitor_cookie: str | None) -> tuple[str, str, str]:
    visitor_id = visitor_cookie or secrets.token_urlsafe(18)
    if not visitor_cookie:
        set_visitor_cookie(response, visitor_id, request)
    actor_hash = request_fingerprint(request, visitor_id)
    anonymous_name = f"مستخدم مجهول #{100 + int(actor_hash[:8], 16) % 900}"
    return visitor_id, actor_hash, anonymous_name


async def _rating_summary(universe_id: int, actor_hash: str | None = None) -> RatingSummary:
    aggregate = await db.ratings.aggregate(
        [
            {"$match": {"universe_id": universe_id}},
            {"$group": {"_id": None, "average": {"$avg": "$stars"}, "count": {"$sum": 1}}},
        ]
    ).to_list(1)
    user_rating = None
    if actor_hash:
        own = await db.ratings.find_one({"universe_id": universe_id, "actor_hash": actor_hash})
        user_rating = own.get("stars") if own else None
    if not aggregate:
        return RatingSummary(average=0, count=0, user_rating=user_rating)
    return RatingSummary(
        average=round(float(aggregate[0]["average"]), 1),
        count=int(aggregate[0]["count"]),
        user_rating=user_rating,
    )


@router.get("/community/games/{universe_id}", response_model=CommunityResponse)
async def get_game_community(
    universe_id: int,
    request: Request,
    mkhtasar_visitor: str | None = Cookie(default=None),
) -> CommunityResponse:
    actor_hash = request_fingerprint(request, mkhtasar_visitor) if mkhtasar_visitor else None
    documents = await db.comments.find(
        {"universe_id": universe_id, "status": "published"}, {"actor_hash": 0, "fingerprint": 0}
    ).sort("created_at", -1).limit(50).to_list(50)
    return CommunityResponse(
        rating=await _rating_summary(universe_id, actor_hash),
        comments=[Comment(**document) for document in documents],
    )


@router.post("/community/games/{universe_id}/ratings", response_model=RatingSummary)
async def rate_game(
    universe_id: int,
    payload: RatingInput,
    request: Request,
    response: Response,
    mkhtasar_visitor: str | None = Cookie(default=None),
) -> RatingSummary:
    _, actor_hash, _ = _visitor(request, response, mkhtasar_visitor)
    await db.ratings.update_one(
        {"universe_id": universe_id, "actor_hash": actor_hash},
        {"$set": {"stars": payload.stars, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )
    return await _rating_summary(universe_id, actor_hash)


@router.post("/community/games/{universe_id}/comments", response_model=Comment)
async def create_comment(
    universe_id: int,
    payload: CommentCreate,
    request: Request,
    response: Response,
    mkhtasar_visitor: str | None = Cookie(default=None),
) -> Comment:
    _, actor_hash, anonymous_name = _visitor(request, response, mkhtasar_visitor)
    text = " ".join(payload.text.split())
    lowered = text.casefold()
    if any(term in lowered for term in BLOCKED_TERMS) or len(re.findall(r"https?://", lowered)) > 1:
        raise HTTPException(status_code=400, detail="Comment contains blocked or unsafe content")
    now = datetime.now(timezone.utc)
    recent = await db.comments.count_documents(
        {"actor_hash": actor_hash, "created_at": {"$gt": now - timedelta(hours=1)}}
    )
    if recent >= 5:
        raise HTTPException(status_code=429, detail="Comment limit reached; try again later")
    last = await db.comments.find_one({"actor_hash": actor_hash}, sort=[("created_at", -1)])
    if last and last["created_at"].replace(tzinfo=last["created_at"].tzinfo or timezone.utc) > now - timedelta(seconds=30):
        raise HTTPException(status_code=429, detail="Please wait before posting another comment")
    duplicate = await db.comments.find_one(
        {"actor_hash": actor_hash, "universe_id": universe_id, "normalized_text": lowered, "created_at": {"$gt": now - timedelta(days=1)}}
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="Duplicate comment")
    comment = Comment(
        id=str(uuid.uuid4()),
        universe_id=universe_id,
        anonymous_name=anonymous_name,
        text=text,
        status="published",
        created_at=now,
    )
    await db.comments.insert_one({**comment.model_dump(mode="python"), "actor_hash": actor_hash, "normalized_text": lowered})
    return comment


@router.post("/community/comments/{comment_id}/reports", response_model=Report)
async def report_comment(
    comment_id: str,
    payload: ReportCreate,
    request: Request,
    response: Response,
    mkhtasar_visitor: str | None = Cookie(default=None),
) -> Report:
    _, actor_hash, _ = _visitor(request, response, mkhtasar_visitor)
    comment = await db.comments.find_one({"id": comment_id})
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    if await db.reports.find_one({"comment_id": comment_id, "actor_hash": actor_hash}):
        raise HTTPException(status_code=409, detail="Comment already reported")
    report = Report(id=str(uuid.uuid4()), comment_id=comment_id, universe_id=comment["universe_id"], reason=payload.reason, details=payload.details, status="open", created_at=datetime.now(timezone.utc))
    await db.reports.insert_one({**report.model_dump(mode="python"), "actor_hash": actor_hash})
    await db.comments.update_one({"id": comment_id}, {"$inc": {"report_count": 1}})
    return report


@router.get("/admin/comments", response_model=list[Comment])
async def admin_comments(session=Depends(get_admin_session)) -> list[Comment]:
    documents = await db.comments.find({}, {"actor_hash": 0, "normalized_text": 0}).sort("created_at", -1).limit(200).to_list(200)
    return [Comment(**document) for document in documents]


@router.patch("/admin/comments/{comment_id}", response_model=Comment)
async def moderate_comment(comment_id: str, status: str, session=Depends(get_admin_session)) -> Comment:
    if status not in {"published", "hidden"}:
        raise HTTPException(status_code=400, detail="Invalid comment status")
    document = await db.comments.find_one_and_update({"id": comment_id}, {"$set": {"status": status}}, return_document=True)
    if not document:
        raise HTTPException(status_code=404, detail="Comment not found")
    return Comment(**document)


@router.delete("/admin/comments/{comment_id}")
async def delete_comment(comment_id: str, session=Depends(get_admin_session)) -> dict[str, bool]:
    result = await db.comments.delete_one({"id": comment_id})
    return {"success": result.deleted_count == 1}


@router.get("/admin/reports", response_model=list[Report])
async def admin_reports(session=Depends(get_admin_session)) -> list[Report]:
    documents = await db.reports.find({}, {"actor_hash": 0}).sort("created_at", -1).limit(200).to_list(200)
    return [Report(**document) for document in documents]


@router.patch("/admin/reports/{report_id}", response_model=Report)
async def moderate_report(report_id: str, status: str, session=Depends(get_admin_session)) -> Report:
    if status not in {"open", "resolved", "dismissed"}:
        raise HTTPException(status_code=400, detail="Invalid report status")
    document = await db.reports.find_one_and_update({"id": report_id}, {"$set": {"status": status}}, return_document=True)
    if not document:
        raise HTTPException(status_code=404, detail="Report not found")
    return Report(**document)


@router.get("/admin/ratings")
async def admin_ratings(session=Depends(get_admin_session)) -> list[dict]:
    documents = await db.ratings.find({}, {"_id": 0, "actor_hash": 0}).sort("updated_at", -1).limit(200).to_list(200)
    return documents


@router.delete("/admin/ratings/{universe_id}")
async def delete_game_ratings(universe_id: int, session=Depends(get_admin_session)) -> dict[str, int]:
    result = await db.ratings.delete_many({"universe_id": universe_id})
    return {"deleted": result.deleted_count}