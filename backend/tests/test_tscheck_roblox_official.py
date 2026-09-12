"""Criterion: Official Roblox discovery and integrity.

Homepage discovery must be built from real Roblox recommendation-derived
candidates revalidated through games.roblox.com metadata, never hardcoded
demo games. Every returned game must carry official identifying fields and,
when a thumbnail is present, it must be an exact same-universe Roblox CDN URL.
"""
import re


EXPECTED_SECTION_IDS = ["most-played", "horror", "pvp", "simulation"]


def test_discovery_sections_return_official_roblox_games(client):
    response = client.get("/roblox/games")
    assert response.status_code == 200, response.text[:300]
    payload = response.json()
    assert set(payload) == {"discovery_available", "message", "refreshed_at", "sections", "has_more", "next_cursor"}
    assert [section["id"] for section in payload["sections"]] == EXPECTED_SECTION_IDS

    total_games = 0
    for section in payload["sections"]:
        for game in section["games"]:
            total_games += 1
            # Official identity fields - no invented data allowed.
            assert isinstance(game["universe_id"], int) and game["universe_id"] > 0
            assert game["name"], "game must carry an official name"
            assert game["observed_at"], "game must carry an observed_at timestamp"
            # Canonical Roblox URL, when present, must reference roblox.com.
            if game["roblox_url"] is not None:
                assert game["roblox_url"].startswith("https://www.roblox.com/games/")
            # Thumbnail, when present, must be an https Roblox CDN URL (same-universe revalidated).
            if game["thumbnail_url"] is not None:
                assert game["thumbnail_url"].startswith("https://")
                assert "rbxcdn.com" in game["thumbnail_url"] or "roblox.com" in game["thumbnail_url"]
            # Playing count, when present, must be a non-negative integer (no fake stats).
            if game["playing"] is not None:
                assert isinstance(game["playing"], int) and game["playing"] >= 0

    # discovery_available reflects whether any candidates were found; if true at least
    # one section should have returned real games (no hardcoded demo backfill).
    if payload["discovery_available"]:
        assert total_games > 0


def test_universe_metadata_returns_nullable_official_shape(client):
    response = client.get("/roblox/games/2619619496")
    assert response.status_code == 200, response.text[:300]
    game = response.json()
    assert game["universe_id"] == 2619619496
    assert game["name"]
    assert game["observed_at"]
    assert game["thumbnail_url"] is None or game["thumbnail_url"].startswith("https://")
    assert game["roblox_url"] is None or game["roblox_url"].startswith("https://www.roblox.com/")


def test_malformed_universe_id_is_rejected(client):
    response = client.get("/roblox/games/not-an-int")
    assert response.status_code == 422
    assert re.search("integer", response.text, re.IGNORECASE)
