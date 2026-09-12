# مختصر — Living Product Spec

## What it does

مختصر is a full Arabic RTL Roblox discovery MVP. It automatically builds a candidate pool from Roblox's public recommendations endpoint, then revalidates every displayed game through official metadata, votes, and thumbnail endpoints. The public product includes game discovery, game details, anonymous ratings/comments, comment reports, manually published news, and a private administrator dashboard.

## Data model

The backend maps official Roblox `universe_id`, `root_place_id`, `name`, `description`, `playing`, exact universe-matched `thumbnail_url`, official genre fields, visits, max players, optional favorites/votes, `roblox_url`, and `observed_at` into `RobloxGame`. Results are cached in MongoDB for 180 seconds. A small set of real universes is used only as recommendation seeds; seeds are not a manually maintained displayed-game list. “الأكثر لعبًا الآن” includes only games whose official live `playing` value is strictly greater than 1,000 and sorts them descending by that value. Horror, PvP, and Simulation continue to use only Roblox's official genre fields.

Before game responses reach the frontend, Gemini 3 Flash transliterates game names into Arabic and translates descriptions fully into Arabic. Translations are stored separately in MongoDB by `universe_id` plus a SHA-256 hash of the official source name/description. Cached translations are reused until Roblox changes the source text; stale Arabic remains available if the translation provider temporarily fails. IDs, thumbnails, statistics, URLs, genres, layout, and interactions remain unchanged.

Game discovery has no application-level candidate or per-section maximum. The backend keeps an opaque, expiring Mongo discovery cursor that walks Roblox recommendation pages and expands newly recommended universes as additional official recommendation sources. Duplicate universe IDs are suppressed, including Roblox pages that advance `nextPaginationKey` while repeating the same results. Metadata reads are batched in groups of 50 only to respect Roblox's per-request contract. The frontend accumulates every “عرض المزيد” response, deduplicates by `universe_id`, and re-sorts live activity until the official recommendation graph is exhausted.

MongoDB also stores administrator records and sessions, news, uploaded news images, anonymous ratings, comments, reports, and future manual content records.

## Key flows

1. Browse the five primary sections: most played now, Horror, PvP, Simulation, and Roblox News.
2. Expand a game section with “عرض المزيد”, open a game details page, and launch the canonical Roblox URL.
3. Rate a game once per anonymous visitor identity, post rate-limited anonymous comments, and report unsafe comments.
4. Read administrator-published news articles.
5. Sign in at `/admin/login` as the seeded administrator to create/edit/publish/delete news, upload news images, moderate comments/reports, manage ratings, and prepare future manual/creator/featured/promoted content.

## Auth and roles

Public visitors do not register. An httpOnly anonymous visitor cookie supports abuse controls and stable anonymous names. The administrator uses a separate PBKDF2-verified account and opaque httpOnly, SameSite session cookie stored as a hash in MongoDB. All administrator mutation endpoints enforce the admin session dependency. Credentials are documented only in `memory/test_credentials.md` for testing/handoff.

## Visual direction

Premium, clean, responsive dark presentation centered on MUKHTASAR purple `#130339` and white. The layout uses dense editorial spacing, subtle grid texture, restrained motion, responsive game grids, and a purpose-built mobile menu.