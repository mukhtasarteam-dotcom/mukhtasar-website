"""Criterion: Anonymous ratings, comments, and reporting.

A visitor without registration can submit/update a 1-5 star rating, post a
safely constrained anonymous comment, see an anonymous numbered name, and
report a comment. Duplicate/flood/offensive protections return controlled
client errors (never a 500).
"""
import uuid

UNIVERSE_ID = 10563114921  # Steal An Egg - present in current live discovery pool


def test_anonymous_visitor_can_rate_and_update_rating(client):
    response = client.post(f"/community/games/{UNIVERSE_ID}/ratings", json={"stars": 4})
    assert response.status_code == 200, response.text[:300]
    summary = response.json()
    assert summary["count"] >= 1
    assert summary["user_rating"] == 4

    # Same anonymous visitor (cookie jar reused by httpx.Client) updates rating.
    response2 = client.post(f"/community/games/{UNIVERSE_ID}/ratings", json={"stars": 2})
    assert response2.status_code == 200, response2.text[:300]
    assert response2.json()["user_rating"] == 2


def test_rating_out_of_range_is_rejected(client):
    response = client.post(f"/community/games/{UNIVERSE_ID}/ratings", json={"stars": 9})
    assert response.status_code == 422


def test_anonymous_comment_gets_numbered_name_and_appears_in_list(client):
    text = f"tscheck-comment-{uuid.uuid4().hex[:8]} great game, enjoyed playing it a lot"
    response = client.post(f"/community/games/{UNIVERSE_ID}/comments", json={"text": text})
    assert response.status_code == 200, response.text[:300]
    comment = response.json()
    assert comment["text"] == text
    assert comment["anonymous_name"], "comment must carry an anonymous display name"

    listing = client.get(f"/community/games/{UNIVERSE_ID}")
    assert listing.status_code == 200
    ids = [c["id"] for c in listing.json()["comments"]]
    assert comment["id"] in ids


def test_comment_below_min_length_is_rejected(client):
    response = client.post(f"/community/games/{UNIVERSE_ID}/comments", json={"text": "hi"})
    assert response.status_code == 422


def test_report_comment_then_duplicate_report_is_controlled(client):
    text = f"tscheck-comment-report-{uuid.uuid4().hex[:8]} this is a normal comment for reporting"
    created = client.post(f"/community/games/{UNIVERSE_ID}/comments", json={"text": text})
    assert created.status_code == 200, created.text[:300]
    comment_id = created.json()["id"]

    first = client.post(f"/community/comments/{comment_id}/reports", json={"reason": "offensive"})
    assert first.status_code == 200, first.text[:300]

    duplicate = client.post(f"/community/comments/{comment_id}/reports", json={"reason": "offensive"})
    assert duplicate.status_code in (400, 409), duplicate.text[:300]


def test_report_with_invalid_reason_is_rejected(client):
    text = f"tscheck-comment-badreason-{uuid.uuid4().hex[:8]} another normal comment here"
    created = client.post(f"/community/games/{UNIVERSE_ID}/comments", json={"text": text})
    assert created.status_code == 200
    comment_id = created.json()["id"]
    response = client.post(f"/community/comments/{comment_id}/reports", json={"reason": "not-a-real-reason"})
    assert response.status_code == 422
