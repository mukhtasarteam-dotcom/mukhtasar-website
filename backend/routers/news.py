import base64
import binascii
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response

from lib.db import db
from lib.security import get_admin_session
from models.news import ManualContent, ManualContentCreate, NewsArticle, NewsCreate, NewsUpdate, UploadInput, UploadResult


router = APIRouter(tags=["news"])


def _article(document: dict) -> NewsArticle:
    return NewsArticle(**document)


@router.get("/news", response_model=list[NewsArticle])
async def public_news(limit: int = 20) -> list[NewsArticle]:
    limit = max(1, min(limit, 50))
    documents = await db.news.find({"published": True}).sort("publication_date", -1).limit(limit).to_list(limit)
    return [_article(document) for document in documents]


@router.get("/news/{article_id}", response_model=NewsArticle)
async def public_news_article(article_id: str) -> NewsArticle:
    document = await db.news.find_one({"id": article_id, "published": True})
    if not document:
        raise HTTPException(status_code=404, detail="News article not found")
    return _article(document)


@router.get("/admin/news", response_model=list[NewsArticle])
async def admin_news(session=Depends(get_admin_session)) -> list[NewsArticle]:
    documents = await db.news.find({}).sort("publication_date", -1).limit(200).to_list(200)
    return [_article(document) for document in documents]


@router.post("/admin/news", response_model=NewsArticle)
async def create_news(payload: NewsCreate, session=Depends(get_admin_session)) -> NewsArticle:
    now = datetime.now(timezone.utc)
    article = NewsArticle(id=str(uuid.uuid4()), created_at=now, updated_at=now, **payload.model_dump())
    await db.news.insert_one(article.model_dump(mode="python"))
    return article


@router.put("/admin/news/{article_id}", response_model=NewsArticle)
async def update_news(article_id: str, payload: NewsUpdate, session=Depends(get_admin_session)) -> NewsArticle:
    changes = payload.model_dump(exclude_unset=True)
    changes["updated_at"] = datetime.now(timezone.utc)
    document = await db.news.find_one_and_update({"id": article_id}, {"$set": changes}, return_document=True)
    if not document:
        raise HTTPException(status_code=404, detail="News article not found")
    return _article(document)


@router.delete("/admin/news/{article_id}")
async def delete_news(article_id: str, session=Depends(get_admin_session)) -> dict[str, bool]:
    result = await db.news.delete_one({"id": article_id})
    return {"success": result.deleted_count == 1}


@router.post("/admin/uploads", response_model=UploadResult)
async def upload_image(payload: UploadInput, session=Depends(get_admin_session)) -> UploadResult:
    try:
        data = base64.b64decode(payload.data_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Invalid image data") from exc
    if len(data) > 2 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image must be 2 MB or smaller")
    signatures = {"image/jpeg": (b"\xff\xd8\xff",), "image/png": (b"\x89PNG\r\n\x1a\n",), "image/webp": (b"RIFF",)}
    if not any(data.startswith(signature) for signature in signatures[payload.content_type]):
        raise HTTPException(status_code=400, detail="Image signature does not match its content type")
    upload_id = str(uuid.uuid4())
    await db.uploads.insert_one({"id": upload_id, "filename": payload.filename, "content_type": payload.content_type, "data": data, "created_at": datetime.now(timezone.utc)})
    return UploadResult(id=upload_id, url=f"/api/uploads/{upload_id}")


@router.get("/uploads/{upload_id}")
async def get_upload(upload_id: str) -> Response:
    document = await db.uploads.find_one({"id": upload_id})
    if not document:
        raise HTTPException(status_code=404, detail="Image not found")
    return Response(content=document["data"], media_type=document["content_type"], headers={"Cache-Control": "public, max-age=86400"})


@router.get("/admin/content", response_model=list[ManualContent])
async def admin_content(session=Depends(get_admin_session)) -> list[ManualContent]:
    documents = await db.manual_content.find({}).sort("created_at", -1).to_list(200)
    return [ManualContent(**document) for document in documents]


@router.post("/admin/content", response_model=ManualContent)
async def create_manual_content(payload: ManualContentCreate, session=Depends(get_admin_session)) -> ManualContent:
    now = datetime.now(timezone.utc)
    item = ManualContent(id=str(uuid.uuid4()), created_at=now, updated_at=now, **payload.model_dump())
    await db.manual_content.insert_one(item.model_dump(mode="python"))
    return item


@router.put("/admin/content/{item_id}", response_model=ManualContent)
async def update_manual_content(item_id: str, payload: ManualContentCreate, session=Depends(get_admin_session)) -> ManualContent:
    changes = {**payload.model_dump(), "updated_at": datetime.now(timezone.utc)}
    document = await db.manual_content.find_one_and_update({"id": item_id}, {"$set": changes}, return_document=True)
    if not document:
        raise HTTPException(status_code=404, detail="Content item not found")
    return ManualContent(**document)


@router.delete("/admin/content/{item_id}")
async def delete_manual_content(item_id: str, session=Depends(get_admin_session)) -> dict[str, bool]:
    result = await db.manual_content.delete_one({"id": item_id})
    return {"success": result.deleted_count == 1}