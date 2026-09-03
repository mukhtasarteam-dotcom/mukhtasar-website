# مختصر — Living Product Spec

## What it does

مختصر is a single-page Arabic RTL discovery site for Roblox games. It now uses an official-only server-side Roblox adapter for metadata and exact thumbnails. Roblox's documented public APIs do not currently provide seedless catalog discovery for Trending, Horror, or PvP, so those sections intentionally show an honest unavailable state instead of demo data.

## Data model

The backend maps official Roblox `universe_id`, `root_place_id`, `name`, `description`, `playing`, exact `thumbnail_url`, official genre category, optional favorites/votes, `roblox_url`, and `observed_at` into `RobloxGame`. Results are cached in MongoDB for 180 seconds and refreshed through official API reads. No fake records or statistics remain in the frontend.

## Key flows

1. Land on the dark gaming homepage and scan the hero summary.
2. Use the header or hero anchors to jump to Trending, Horror, or PvP.
3. Review official game cards when a compliant discovery provider supplies universe IDs.
4. Open a game's “العب على روبلوكس” button in a new tab using its API-returned URL.

## Auth and roles

No authentication, accounts, roles, or credentials exist in this prototype.

## Visual direction

Dark premium cyberpunk-minimal aesthetic, Arabic system-safe typography, white text, near-black surfaces, and Roblox neon lime as the primary accent. Horror and PvP sections use restrained red and blue supporting accents.