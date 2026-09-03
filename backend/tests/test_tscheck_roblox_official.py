import re


def test_seedless_discovery_is_honest_and_empty(client):
    response = client.get("/roblox/games")
    assert response.status_code == 200, response.text[:300]
    payload = response.json()
    assert payload["discovery_available"] is False
    assert "بيانات تجريبية" in payload["message"]
    assert [section["id"] for section in payload["sections"]] == ["trending", "horror", "pvp"]
    assert all(section["available"] is False and section["games"] == [] for section in payload["sections"])


def test_universe_metadata_returns_nullable_official_shape(client):
    response = client.get("/roblox/games", params={"universe_ids": "2619619496"})
    assert response.status_code == 200, response.text[:300]
    payload = response.json()
    assert set(payload) == {"discovery_available", "message", "refreshed_at", "sections"}
    games = [game for section in payload["sections"] for game in section["games"]]
    assert len(games) == 1
    game = games[0]
    assert game["universe_id"] == 2619619496
    assert game["name"]
    assert game["observed_at"]
    assert game["thumbnail_url"] is None or game["thumbnail_url"].startswith("https://")
    assert game["roblox_url"] is None or game["roblox_url"].startswith("https://www.roblox.com/")


def test_malformed_universe_ids_are_rejected(client):
    response = client.get("/roblox/games", params={"universe_ids": "1818,nope"})
    assert response.status_code == 400
    assert re.search("integers", response.text, re.IGNORECASE)
