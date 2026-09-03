# مختصر — Living Product Spec

## What it does

مختصر is a single-page Arabic RTL discovery site for browsing a curated set of Roblox games. It is a static first prototype with no login, payments, Roblox API, or database-backed product flow.

## Data model

The frontend owns local placeholder `Game` records with: `id`, Arabic and English names, category, current-player display, rating, short Arabic description, cover image URL, and a Roblox launch URL. Games are grouped into `trending`, `horror`, and `pvp` sections.

## Key flows

1. Land on the dark gaming homepage and scan the hero summary.
2. Use the header or hero anchors to jump to Trending, Horror, or PvP.
3. Review game cards with category, live-looking player count, rating, description, and cover art.
4. Open a game's “العب على روبلوكس” button in a new tab using its placeholder/curated Roblox URL.

## Auth and roles

No authentication, accounts, roles, or credentials exist in this prototype.

## Visual direction

Dark premium cyberpunk-minimal aesthetic, Arabic Tajawal typography, white text, near-black surfaces, and Roblox neon lime as the primary accent. Horror and PvP sections use restrained red and blue supporting accents.