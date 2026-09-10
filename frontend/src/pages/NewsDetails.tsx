import { ArrowRight, CalendarDays } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { SiteShell } from "@/components/SiteShell";
import { fetchNewsArticle } from "@/lib/mukhtasar";

export default function NewsDetails() {
  const { articleId = "" } = useParams();
  const query = useQuery({ queryKey: ["news", articleId], queryFn: () => fetchNewsArticle(articleId), enabled: Boolean(articleId) });
  if (query.isLoading) return <SiteShell><main className="min-h-[65vh] px-4 py-24 text-center" data-testid="news-detail-loading">جارٍ تحميل الخبر...</main></SiteShell>;
  if (!query.data) return <SiteShell><main className="min-h-[65vh] px-4 py-24 text-center" data-testid="news-detail-error"><h1 className="text-3xl font-black">الخبر غير متاح</h1><Link to="/" className="mt-5 inline-flex text-sm text-white/50">العودة للرئيسية</Link></main></SiteShell>;
  const article = query.data;
  return <SiteShell><main className="mx-auto max-w-4xl px-4 py-10 sm:px-6 sm:py-16" data-testid="news-detail-page"><Link to="/#news" className="inline-flex items-center gap-2 text-sm font-bold text-white/50 hover:text-white" data-testid="news-back-link"><ArrowRight className="size-4" /> العودة للأخبار</Link>{article.image_url && <img src={article.image_url} alt={article.title} className="mt-8 aspect-[16/8] w-full rounded-3xl border border-white/10 object-cover" data-testid="news-detail-image" />}<article className="mt-8 rounded-3xl border border-white/10 bg-[#130339]/65 p-6 sm:p-10"><div className="flex items-center gap-2 text-xs font-bold text-white/40" data-testid="news-detail-date"><CalendarDays className="size-4" />{new Date(article.publication_date).toLocaleDateString("ar", { dateStyle: "long" })}</div><h1 className="mt-5 text-4xl font-black leading-tight sm:text-5xl" data-testid="news-detail-title">{article.title}</h1><div className="mt-8 whitespace-pre-line text-base leading-9 text-white/65" data-testid="news-detail-content">{article.content}</div></article></main></SiteShell>;
}