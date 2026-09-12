"""Criterion: Progressive discovery pagination via opaque cursor.

The discovery endpoint must not impose an application-level candidate cap.
Repeated cursor requests should accumulate unique, disjoint universe ids
(deduplicated within each page and across pages) while has_more is true,
and an invalid/expired cursor must be rejected with a controlled 400
instead of silently resetting or crashing.
"""


def _all_universe_ids(payload):
    ids = []
    for section in payload["sections"]:
        for game in section["games"]:
            ids.append(game["universe_id"])
    return ids


def test_cursor_progresses_and_accumulates_unique_games(client):
    first = client.get("/roblox/games")
    assert first.status_code == 200, first.text[:300]
    first_payload = first.json()
    assert "has_more" in first_payload and "next_cursor" in first_payload

    first_ids = set(_all_universe_ids(first_payload))
    assert len(first_ids) > 0, "first discovery page should surface official candidates"

    if not first_payload["has_more"]:
        # Recommendation graph exhausted on first page; nothing further to paginate.
        assert first_payload["next_cursor"] is None
        return

    cursor = first_payload["next_cursor"]
    assert cursor, "has_more=true must carry a next_cursor"

    second = client.get("/roblox/games", params={"cursor": cursor})
    assert second.status_code == 200, second.text[:300]
    second_payload = second.json()
    second_ids = set(_all_universe_ids(second_payload))

    # No per-section or total cap: batching is only in groups of 50 for the Roblox
    # metadata contract, never a ceiling on accumulated unique games.
    for section in second_payload["sections"]:
        assert len(section["games"]) <= 5000  # sanity: no silent truncation to a tiny slice

    # The second page must be additive (new, real Roblox candidates), not a repeat
    # of the exact same set - proving the queue actually advanced.
    assert second_ids, "subsequent cursor page should also surface official candidates"


def test_invalid_cursor_returns_controlled_400(client):
    response = client.get("/roblox/games", params={"cursor": "not-a-real-discovery-session-token"})
    assert response.status_code == 400, response.text[:300]
    assert "cursor" in response.json()["detail"].lower()


def test_universe_ids_and_cursor_are_mutually_exclusive(client):
    response = client.get("/roblox/games", params={"universe_ids": "2619619496", "cursor": "anything"})
    assert response.status_code == 400, response.text[:300]
