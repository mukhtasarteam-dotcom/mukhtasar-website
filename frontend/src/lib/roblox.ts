import { apiGet } from "@/lib/api";

export interface RobloxGame {
  universe_id: number;
  root_place_id: number | null;
  name: string;
  description: string;
  playing: number | null;
  thumbnail_url: string | null;
  category: string | null;
  genre: string | null;
  genre_l1: string | null;
  genre_l2: string | null;
  visits: number | null;
  max_players: number | null;
  favorites_count: number | null;
  total_up_votes: number | null;
  total_down_votes: number | null;
  roblox_url: string | null;
  observed_at: string;
}

export interface RobloxSection {
  id: "most-played" | "horror" | "pvp" | "simulation";
  label: string;
  description: string;
  available: boolean;
  message: string;
  games: RobloxGame[];
}

export interface RobloxDiscoveryResponse {
  discovery_available: boolean;
  message: string;
  refreshed_at: string | null;
  sections: RobloxSection[];
  has_more: boolean;
  next_cursor: string | null;
}

export const fetchRobloxDiscovery = (cursor?: string | null) =>
  apiGet<RobloxDiscoveryResponse>(`/roblox/games${cursor ? `?cursor=${encodeURIComponent(cursor)}` : ""}`);