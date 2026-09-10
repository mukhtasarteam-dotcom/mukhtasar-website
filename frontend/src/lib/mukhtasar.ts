import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from "@/lib/api";
import type { RobloxGame } from "@/lib/roblox";

export interface RatingSummary {
  average: number;
  count: number;
  user_rating: number | null;
}

export interface CommentItem {
  id: string;
  universe_id: number;
  anonymous_name: string;
  text: string;
  status: "published" | "hidden";
  report_count: number;
  created_at: string;
}

export interface ReportItem {
  id: string;
  comment_id: string;
  universe_id: number;
  reason: string;
  details: string;
  status: "open" | "resolved" | "dismissed";
  created_at: string;
}

export interface CommunityResponse {
  rating: RatingSummary;
  comments: CommentItem[];
}

export interface NewsArticle {
  id: string;
  title: string;
  content: string;
  image_url: string | null;
  publication_date: string;
  published: boolean;
  created_at: string;
  updated_at: string;
}

export interface NewsPayload {
  title: string;
  content: string;
  image_url: string | null;
  publication_date: string;
  published: boolean;
}

export interface AdminSession {
  authenticated: boolean;
  email: string;
  role: string;
}

export interface UploadResult { id: string; url: string }

export interface ManualContent {
  id: string;
  kind: "manual" | "creator" | "featured" | "promoted";
  title: string;
  notes: string;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface RatingRecord { universe_id: number; stars: number; updated_at: string }

export const fetchGame = (id: number) => apiGet<RobloxGame>(`/roblox/games/${id}`);
export const fetchCommunity = (id: number) => apiGet<CommunityResponse>(`/community/games/${id}`);
export const rateGame = (id: number, stars: number) => apiPost<RatingSummary>(`/community/games/${id}/ratings`, { stars });
export const commentOnGame = (id: number, text: string) => apiPost<CommentItem>(`/community/games/${id}/comments`, { text, website: "" });
export const reportComment = (id: string, reason: string) => apiPost<ReportItem>(`/community/comments/${id}/reports`, { reason, details: "" });

export const fetchNews = (limit = 20) => apiGet<NewsArticle[]>(`/news?limit=${limit}`);
export const fetchNewsArticle = (id: string) => apiGet<NewsArticle>(`/news/${id}`);

export const loginAdmin = (email: string, password: string) => apiPost<AdminSession>("/auth/admin/login", { email, password });
export const fetchAdminSession = () => apiGet<AdminSession>("/auth/admin/session");
export const logoutAdmin = () => apiPost<{ success: boolean }>("/auth/admin/logout");
export const fetchAdminNews = () => apiGet<NewsArticle[]>("/admin/news");
export const createNews = (payload: NewsPayload) => apiPost<NewsArticle>("/admin/news", payload);
export const updateNews = (id: string, payload: Partial<NewsPayload>) => apiPut<NewsArticle>(`/admin/news/${id}`, payload);
export const deleteNews = (id: string) => apiDelete<{ success: boolean }>(`/admin/news/${id}`);
export const uploadNewsImage = (filename: string, contentType: string, dataBase64: string) => apiPost<UploadResult>("/admin/uploads", { filename, content_type: contentType, data_base64: dataBase64 });
export const fetchAdminComments = () => apiGet<CommentItem[]>("/admin/comments");
export const moderateComment = (id: string, status: "published" | "hidden") => apiPatch<CommentItem>(`/admin/comments/${id}?status=${status}`);
export const deleteComment = (id: string) => apiDelete<{ success: boolean }>(`/admin/comments/${id}`);
export const fetchAdminReports = () => apiGet<ReportItem[]>("/admin/reports");
export const moderateReport = (id: string, status: "resolved" | "dismissed") => apiPatch<ReportItem>(`/admin/reports/${id}?status=${status}`);
export const fetchAdminRatings = () => apiGet<RatingRecord[]>("/admin/ratings");
export const deleteGameRatings = (id: number) => apiDelete<{ deleted: number }>(`/admin/ratings/${id}`);
export const fetchAdminContent = () => apiGet<ManualContent[]>("/admin/content");
export const createManualContent = (payload: Omit<ManualContent, "id" | "created_at" | "updated_at">) => apiPost<ManualContent>("/admin/content", payload);
export const updateManualContent = (id: string, payload: Omit<ManualContent, "id" | "created_at" | "updated_at">) => apiPut<ManualContent>(`/admin/content/${id}`, payload);
export const deleteManualContent = (id: string) => apiDelete<{ success: boolean }>(`/admin/content/${id}`);