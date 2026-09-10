"""Criterion: News publishing and reading.

Authenticated admin can add/edit/delete/publish/unpublish news; only
published articles appear publicly and unauthenticated writes are blocked.
"""
import uuid
from datetime import datetime, timezone

ADMIN_EMAIL = "admin@mokhtasar.com"
ADMIN_PASSWORD = "Cf7i7YNG24XyXgg2"


def _login(client):
    response = client.post("/auth/admin/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert response.status_code == 200, response.text[:300]
    return response


def test_unauthenticated_news_write_is_blocked(client):
    payload = {
        "title": "tscheck unauth news",
        "content": "x" * 25,
        "publication_date": datetime.now(timezone.utc).isoformat(),
        "published": True,
    }
    response = client.post("/admin/news", json=payload)
    assert response.status_code in (401, 403), response.text[:300]


def test_admin_can_publish_news_and_it_appears_publicly_then_unpublish_hides_it(client):
    _login(client)
    suffix = uuid.uuid4().hex[:8]
    title = f"tscheck-news-{suffix}"
    create = client.post(
        "/admin/news",
        json={
            "title": title,
            "content": "tscheck news content body that is long enough to pass validation." * 1,
            "publication_date": datetime.now(timezone.utc).isoformat(),
            "published": True,
        },
    )
    assert create.status_code == 200, create.text[:300]
    article = create.json()
    article_id = article["id"]
    assert article["published"] is True

    public_list = client.get("/news")
    assert public_list.status_code == 200
    public_ids = [a["id"] for a in public_list.json()]
    assert article_id in public_ids

    # Edit -> unpublish and it must disappear from the public feed.
    update = client.put(
        f"/admin/news/{article_id}",
        json={
            "title": title,
            "content": "tscheck news content body updated, still long enough to pass validation.",
            "publication_date": datetime.now(timezone.utc).isoformat(),
            "published": False,
        },
    )
    assert update.status_code == 200, update.text[:300]
    assert update.json()["published"] is False

    public_list_2 = client.get("/news")
    public_ids_2 = [a["id"] for a in public_list_2.json()]
    assert article_id not in public_ids_2

    # Cleanup.
    deleted = client.delete(f"/admin/news/{article_id}")
    assert deleted.status_code == 200, deleted.text[:300]

    admin_list = client.get("/admin/news")
    assert article_id not in [a["id"] for a in admin_list.json()]
