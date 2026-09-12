"""Criterion: Most Played (الأكثر لعبًا الآن) strict >1000 threshold and ordering.

Every game surfaced in the most-played section must have an official,
non-null playing count strictly greater than MOST_PLAYED_MIN_ACTIVE_PLAYERS
(1000), and the section must be sorted descending by that playing count.
This threshold is scoped to most-played only; other sections (horror, pvp,
simulation) keep their existing official genre classification and may
legitimately include games with playing <= 1000.
"""

MOST_PLAYED_MIN_ACTIVE_PLAYERS = 1000


def _most_played_games(payload):
    for section in payload["sections"]:
        if section["id"] == "most-played":
            return section["games"]
    raise AssertionError("most-played section missing from response")


def test_most_played_all_games_strictly_above_threshold_and_sorted(client):
    response = client.get("/roblox/games")
    assert response.status_code == 200, response.text[:300]
    payload = response.json()

    games = _most_played_games(payload)
    assert isinstance(games, list)

    playing_values = []
    for game in games:
        assert game["playing"] is not None, "most-played game must have a known playing count"
        assert isinstance(game["playing"], int)
        assert game["playing"] > MOST_PLAYED_MIN_ACTIVE_PLAYERS, (
            f"universe {game['universe_id']} has playing={game['playing']}, "
            f"violates strict >{MOST_PLAYED_MIN_ACTIVE_PLAYERS} threshold"
        )
        playing_values.append(game["playing"])

    assert playing_values == sorted(playing_values, reverse=True), (
        "most-played games must be sorted descending by playing count"
    )


def test_most_played_threshold_persists_across_load_more(client):
    first = client.get("/roblox/games")
    assert first.status_code == 200, first.text[:300]
    first_payload = first.json()
    first_games = _most_played_games(first_payload)

    if not first_payload.get("has_more"):
        # Nothing more to accumulate; single page already validated above.
        assert first_payload.get("next_cursor") is None
        return

    cursor = first_payload["next_cursor"]
    assert cursor

    second = client.get("/roblox/games", params={"cursor": cursor})
    assert second.status_code == 200, second.text[:300]
    second_payload = second.json()
    second_games = _most_played_games(second_payload)

    merged_by_id = {g["universe_id"]: g for g in first_games}
    for g in second_games:
        merged_by_id[g["universe_id"]] = g

    playing_values = []
    for game in merged_by_id.values():
        assert game["playing"] is not None
        assert game["playing"] > MOST_PLAYED_MIN_ACTIVE_PLAYERS, (
            f"universe {game['universe_id']} has playing={game['playing']} after load-more, "
            f"violates strict >{MOST_PLAYED_MIN_ACTIVE_PLAYERS} threshold"
        )
        playing_values.append(game["playing"])

    # Each page individually must remain sorted descending; the section's
    # own list (as returned per-request) is what the UI renders/accumulates.
    for games in (first_games, second_games):
        values = [g["playing"] for g in games]
        assert values == sorted(values, reverse=True)


def test_other_sections_not_subject_to_most_played_threshold(client):
    response = client.get("/roblox/games")
    assert response.status_code == 200, response.text[:300]
    payload = response.json()

    other_ids = {"horror", "pvp", "simulation"}
    seen = set()
    for section in payload["sections"]:
        if section["id"] in other_ids:
            seen.add(section["id"])
            for game in section["games"]:
                # No threshold enforced here: games may have any non-negative
                # playing count (including <= 1000) as long as it is official.
                if game["playing"] is not None:
                    assert isinstance(game["playing"], int) and game["playing"] >= 0
    assert seen == other_ids
