import { motion } from "motion/react";
import {
  ArrowUpLeft,
  ChevronLeft,
  Eye,
  Flame,
  Gamepad2,
  Radio,
  Shield,
  Sparkles,
  Swords,
} from "lucide-react";
import { Button } from "@/components/ui/button";

type GameCategory = "trending" | "horror" | "pvp";

interface Game {
  id: string;
  nameAr: string;
  nameEn: string;
  category: string;
  players: string;
  rating: string;
  description: string;
  imageUrl: string;
  robloxLink: string;
}

interface GameSection {
  id: GameCategory;
  eyebrow: string;
  title: string;
  description: string;
  accent: string;
  icon: typeof Flame;
  games: Game[];
}

const games: GameSection[] = [
  {
    id: "trending",
    eyebrow: "TRENDING NOW",
    title: "الألعاب الأكثر شيوعاً",
    description: "ألعاب يتحدث عنها الجميع ويلعبونها الآن.",
    accent: "#00FF66",
    icon: Flame,
    games: [
      { id: "blox-fruits", nameAr: "بلوكس فروتس", nameEn: "Blox Fruits", category: "أنمي / مغامرة", players: "342,100", rating: "96%", description: "أصبح سيد السيف أو مستخدم فواكه الأنمي الأسطورية واكتشف بحار Roblox العميقة.", imageUrl: "https://images.unsplash.com/photo-1513807762437-8c8dee6b3776?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/2753915549/Blox-Fruits" },
      { id: "brookhaven", nameAr: "بروكهافن RP", nameEn: "Brookhaven RP", category: "محاكاة / عالم مفتوح", players: "285,400", rating: "89%", description: "عش حياتك الواقعية، امتلك المنازل والسيارات وتواصل مع أصدقائك في المدينة الافتراضية.", imageUrl: "https://images.unsplash.com/photo-1585620385456-4759f9b5c7d9?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/4924922222/Brookhaven-RP" },
      { id: "adopt-me", nameAr: "أدوبت مي!", nameEn: "Adopt Me!", category: "حيوانات / تداول", players: "198,000", rating: "92%", description: "تبنَّ الحيوانات الأليفة النادرة، ربّها وزيّن منزلك وتداولها مع اللاعبين.", imageUrl: "https://images.unsplash.com/photo-1666861986217-b011a4eb7d4b?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/920587237/Adopt-Me" },
    ],
  },
  {
    id: "horror",
    eyebrow: "HORROR & SURVIVAL",
    title: "ألعاب الرعب والإثارة",
    description: "تجارب مظلمة للي يبحثون عن جرعة خوف حقيقية.",
    accent: "#FF3355",
    icon: Eye,
    games: [
      { id: "doors", nameAr: "الأبواب", nameEn: "DOORS", category: "رعب / ألغاز", players: "87,500", rating: "95%", description: "انطلق عبر مئات الأبواب المظلمة واهرب من الكيانات المخيفة التي تتربص بك.", imageUrl: "https://images.unsplash.com/photo-1597839219216-a773cb2473e4?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/6516141723/DOORS" },
      { id: "the-mimic", nameAr: "التقليد", nameEn: "The Mimic", category: "رعب ياباني / غموض", players: "42,300", rating: "91%", description: "تجربة رعب مستوحاة من الفلكلور الياباني. هل يمكنك البقاء حياً أمام المتاهات؟", imageUrl: "https://images.unsplash.com/photo-1572283046480-e990be92d301?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/6243699076/The-Mimic" },
      { id: "evade", nameAr: "إيفيد", nameEn: "Evade", category: "هروب / نجاة", players: "64,100", rating: "93%", description: "اركض بأقصى سرعتك واهرب من الـ Nextbots في أجواء حماسية وسريعة.", imageUrl: "https://images.unsplash.com/photo-1489846986031-7cea03ab8fd0?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/9872472334/Evade" },
    ],
  },
  {
    id: "pvp",
    eyebrow: "PVP & ACTION",
    title: "ألعاب القتال والـ PvP",
    description: "واجه لاعبين من كل مكان وأثبت أنك الأقوى.",
    accent: "#38BDF8",
    icon: Swords,
    games: [
      { id: "the-strongest-battlegrounds", nameAr: "أقوى ساحات القتال", nameEn: "The Strongest Battlegrounds", category: "قتال / أنمي", players: "210,000", rating: "97%", description: "لعبة قتال ثلاثية الأبعاد سريعة بحركات قاضية مستوحاة من ون بنش مان.", imageUrl: "https://images.unsplash.com/photo-1553492206-f609eddc33dd?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/10449761463/The-Strongest-Battlegrounds" },
      { id: "blade-ball", nameAr: "كرة الشفرات", nameEn: "Blade Ball", category: "قتال / ردة فعل", players: "124,000", rating: "94%", description: "تصدَّ للكرة الموجهة إليك بسرعة خارقة واستخدم قدراتك لإقصاء منافسيك.", imageUrl: "https://images.unsplash.com/photo-1511512578047-dfb367046420?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/13772394625/Blade-Ball" },
      { id: "bedwars", nameAr: "حروب الأسرة", nameEn: "BedWars", category: "استراتيجية / قتال فرق", players: "79,800", rating: "90%", description: "احمِ سرير فريقك ودمر أسرّة الخصوم في معارك استراتيجية مليئة بالمفاجآت.", imageUrl: "https://images.unsplash.com/photo-1519608487953-e999c86e7455?auto=format&fit=crop&w=900&q=85", robloxLink: "https://www.roblox.com/games/6872265039/BedWars" },
    ],
  },
];

const navItems = [
  { label: "الرئيسية", href: "#hero", testId: "nav-link-home" },
  { label: "الأكثر شيوعاً", href: "#trending", testId: "nav-link-trending" },
  { label: "ألعاب الرعب", href: "#horror", testId: "nav-link-horror" },
  { label: "قتال و PvP", href: "#pvp", testId: "nav-link-pvp" },
];

function LogoMark() {
  return <div className="relative flex size-10 items-center justify-center rounded-xl border border-lime-300/30 bg-lime-300/10 text-[#00FF66] shadow-[0_0_28px_rgba(0,255,102,0.15)]" data-testid="logo-mark"><Gamepad2 className="size-5" strokeWidth={1.8} /><span className="absolute -bottom-0.5 -left-0.5 size-2 rounded-full border-2 border-[#090B0E] bg-[#00FF66]" data-testid="logo-status-indicator" /></div>;
}

function GameCard({ game, index, accent }: { game: Game; index: number; accent: string }) {
  return <motion.article initial={{ opacity: 0, y: 18 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: 0.18 }} transition={{ duration: 0.45, delay: index * 0.08, ease: "easeOut" }} className="group relative overflow-hidden rounded-2xl border border-[#1E2433] bg-[#11141C] transition-[border-color,box-shadow,transform] duration-300 hover:-translate-y-1.5 hover:border-lime-300/60 hover:shadow-[0_16px_50px_rgba(0,0,0,0.35)]" data-testid={`game-card-${game.id}`}>
    <div className="relative aspect-[16/10] overflow-hidden bg-[#171B26]"><img src={game.imageUrl} alt={`${game.nameAr} - ${game.nameEn}`} className="size-full object-cover opacity-85 transition duration-700 group-hover:scale-105 group-hover:opacity-100" data-testid={`game-image-${game.id}`} /><div className="absolute inset-0 bg-gradient-to-t from-[#11141C] via-transparent to-black/10" /><div className="absolute right-4 top-4 flex items-center gap-2 rounded-full border border-white/10 bg-[#090B0E]/85 px-3 py-1.5 text-xs font-bold text-white backdrop-blur-md" data-testid={`game-players-${game.id}`}><span className="relative flex size-2" aria-hidden="true"><span className="absolute inline-flex size-full animate-ping rounded-full bg-[#00FF66] opacity-70" /><span className="relative inline-flex size-2 rounded-full bg-[#00FF66]" /></span>{game.players} لاعب الآن</div><div className="absolute bottom-4 right-4 flex items-center gap-1.5 text-xs font-semibold text-white/75" data-testid={`game-rating-${game.id}`}><span className="text-[#00FF66]">★</span> {game.rating}</div></div>
    <div className="p-5"><div className="mb-3 flex items-center justify-between gap-3"><span className="rounded-md border border-white/10 bg-white/[0.04] px-2.5 py-1 text-[11px] font-medium" style={{ color: accent }} data-testid={`game-category-${game.id}`}>{game.category}</span><span className="font-mono text-[10px] tracking-[0.18em] text-slate-600" data-testid={`game-index-${game.id}`}>0{index + 1}</span></div><h3 className="text-xl font-extrabold tracking-tight text-white transition-colors duration-200 group-hover:text-[#00FF66]" data-testid={`game-title-${game.id}`}>{game.nameAr}</h3><p className="mt-0.5 text-xs font-medium tracking-wide text-slate-500" data-testid={`game-name-en-${game.id}`}>{game.nameEn}</p><p className="mt-4 min-h-[3.25rem] text-sm leading-7 text-slate-400" data-testid={`game-description-${game.id}`}>{game.description}</p><a href={game.robloxLink} target="_blank" rel="noreferrer" className="mt-5 flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-[#00FF66] px-4 text-sm font-extrabold text-[#061109] transition-[transform,background-color,box-shadow] duration-200 hover:-translate-y-0.5 hover:bg-[#00E65C] hover:shadow-[0_8px_22px_rgba(0,255,102,0.2)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#00FF66]" data-testid={`play-roblox-button-${game.id}`}>العب على روبلوكس <ArrowUpLeft className="size-4" strokeWidth={2.5} /></a></div>
  </motion.article>;
}

function GameSectionBlock({ section }: { section: GameSection }) {
  const Icon = section.icon;
  return <section id={section.id} className="scroll-mt-28 py-16 sm:py-20" data-testid={`section-${section.id}`}><div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between"><div><div className="mb-3 flex items-center gap-2" data-testid={`${section.id}-section-eyebrow`}><Icon className="size-4" style={{ color: section.accent }} strokeWidth={2.2} /><span className="font-mono text-[11px] font-bold tracking-[0.2em]" style={{ color: section.accent }}>{section.eyebrow}</span></div><h2 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl" data-testid={`${section.id}-section-title`}>{section.title}</h2><p className="mt-2 text-sm text-slate-500" data-testid={`${section.id}-section-description`}>{section.description}</p></div><a href={`#${section.id}`} className="group flex items-center gap-1 self-start text-sm font-bold text-slate-400 transition-colors hover:text-white sm:self-auto" data-testid={`view-all-${section.id}-link`}>عرض الكل <ChevronLeft className="size-4 transition-transform duration-200 group-hover:-translate-x-1" /></a></div><div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3" data-testid={`${section.id}-games-grid`}>{section.games.map((game, index) => <GameCard key={game.id} game={game} index={index} accent={section.accent} />)}</div></section>;
}

export default function Home() {
  return <main className="min-h-screen overflow-hidden bg-[#090B0E] text-white" dir="rtl"><header className="sticky top-0 z-50 border-b border-[#1E2433]/80 bg-[#090B0E]/90 backdrop-blur-xl" data-testid="site-header"><div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between gap-5 px-4 sm:px-6 lg:px-8"><a href="#hero" className="flex items-center gap-3" data-testid="brand-link"><LogoMark /><div className="leading-none"><div className="text-xl font-black tracking-tight text-white" data-testid="brand-name">مختصر</div><div className="mt-1 text-[9px] font-bold tracking-[0.25em] text-slate-600" dir="ltr" data-testid="brand-subtitle">ROBLOX DISCOVERY</div></div></a><nav className="hidden items-center gap-7 lg:flex" aria-label="التنقل الرئيسي" data-testid="main-navigation">{navItems.map((item, index) => <a key={item.href} href={item.href} className={`relative py-2 text-sm font-bold transition-colors duration-200 hover:text-white ${index === 0 ? "text-white" : "text-slate-500"}`} data-testid={item.testId}>{item.label}{index === 0 && <span className="absolute -bottom-0.5 right-0 h-0.5 w-5 rounded-full bg-[#00FF66]" aria-hidden="true" />}</a>)}</nav><div className="flex items-center gap-3" data-testid="header-status"><span className="hidden items-center gap-2 text-xs font-bold text-slate-500 sm:flex" data-testid="online-status-label"><Radio className="size-3.5 text-[#00FF66]" /> متصل الآن</span><Button className="h-9 rounded-lg bg-white/[0.05] px-3 text-xs font-bold text-slate-200 hover:bg-white/[0.1] hover:text-white" data-testid="header-browse-button"><Sparkles className="size-3.5 text-[#00FF66]" /> تصفح الكل</Button></div></div><div className="border-t border-[#1E2433]/60 lg:hidden" data-testid="mobile-navigation-wrapper"><nav className="mx-auto flex max-w-7xl gap-6 overflow-x-auto px-4 py-3 sm:px-6" aria-label="التنقل السريع" data-testid="mobile-navigation">{navItems.slice(1).map((item) => <a key={item.href} href={item.href} className="shrink-0 text-xs font-bold text-slate-400 transition-colors hover:text-white" data-testid={`mobile-${item.testId}`}>{item.label}</a>)}</nav></div></header>
    <section id="hero" className="relative isolate border-b border-[#1E2433]/70" data-testid="hero-section"><div className="absolute inset-0 -z-20 bg-[radial-gradient(circle_at_15%_10%,rgba(0,255,102,0.12),transparent_30%),radial-gradient(circle_at_85%_20%,rgba(56,189,248,0.06),transparent_26%)]" /><div className="absolute inset-y-0 left-0 -z-10 hidden w-1/2 bg-cover bg-center opacity-25 mix-blend-screen lg:block" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1672872476232-da16b45c9001?auto=format&fit=crop&w=1400&q=85')" }} aria-hidden="true" /><div className="absolute inset-0 -z-10 bg-gradient-to-l from-[#090B0E] via-[#090B0E]/95 to-[#090B0E]/70" /><div className="mx-auto grid min-h-[520px] max-w-7xl items-center gap-12 px-4 py-20 sm:px-6 lg:grid-cols-[1.1fr_0.9fr] lg:px-8 lg:py-24"><motion.div initial={{ opacity: 0, x: 24 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.7, ease: "easeOut" }} className="max-w-2xl"><div className="mb-6 inline-flex items-center gap-2 rounded-full border border-[#00FF66]/20 bg-[#00FF66]/[0.06] px-3 py-1.5 text-[11px] font-bold text-[#00FF66]" data-testid="hero-kicker"><span className="size-1.5 rounded-full bg-[#00FF66] shadow-[0_0_10px_#00FF66]" /> القائمة المختارة للاعبين</div><h1 className="max-w-xl text-5xl font-black leading-[1.12] tracking-[-0.04em] text-white sm:text-6xl" data-testid="hero-title">اكتشف لعبتك<span className="block text-[#00FF66]">التالية.</span></h1><p className="mt-6 max-w-lg text-base leading-8 text-slate-400 sm:text-lg" data-testid="hero-description">مختصر يجمع لك أفضل تجارب Roblox في مكان واحد. ألعاب تستحق وقتك، مختارة بعناية وتنتظرك الآن.</p><div className="mt-8 flex flex-wrap items-center gap-3" data-testid="hero-actions"><a href="#trending" className="inline-flex h-12 items-center gap-2 rounded-xl bg-[#00FF66] px-5 text-sm font-extrabold text-[#061109] transition-[transform,box-shadow,background-color] duration-200 hover:-translate-y-0.5 hover:bg-[#00E65C] hover:shadow-[0_10px_28px_rgba(0,255,102,0.18)]" data-testid="hero-explore-button">ابدأ الاستكشاف <ArrowUpLeft className="size-4" strokeWidth={2.5} /></a><a href="#horror" className="inline-flex h-12 items-center gap-2 rounded-xl border border-[#1E2433] bg-white/[0.03] px-5 text-sm font-bold text-slate-300 transition-[transform,background-color,border-color] duration-200 hover:-translate-y-0.5 hover:border-white/20 hover:bg-white/[0.07] hover:text-white" data-testid="hero-horror-button"><Eye className="size-4 text-[#FF3355]" /> جرّب الرعب</a></div><div className="mt-12 flex flex-wrap gap-8 border-t border-[#1E2433] pt-6" data-testid="hero-stats"><div data-testid="stat-curated-games"><div className="font-mono text-xl font-bold text-white">100<span className="text-[#00FF66]">+</span></div><div className="mt-1 text-xs text-slate-600">لعبة مختارة</div></div><div data-testid="stat-online-players"><div className="font-mono text-xl font-bold text-white">1.2<span className="text-[#00FF66]">M</span></div><div className="mt-1 text-xs text-slate-600">لاعب نشط الآن</div></div><div data-testid="stat-update-freq"><div className="font-mono text-xl font-bold text-white">24<span className="text-[#00FF66]">/7</span></div><div className="mt-1 text-xs text-slate-600">تحديث مستمر</div></div></div></motion.div><motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.8, delay: 0.15, ease: "easeOut" }} className="relative hidden lg:block" data-testid="hero-feature-card"><div className="absolute -inset-8 rounded-full bg-[#00FF66]/[0.06] blur-3xl" aria-hidden="true" /><div className="relative overflow-hidden rounded-3xl border border-white/10 bg-[#11141C]/80 p-2 shadow-2xl backdrop-blur-sm"><div className="relative aspect-[4/5] overflow-hidden rounded-2xl"><img src="https://images.unsplash.com/photo-1546443046-ed1ce6ffd1ab?auto=format&fit=crop&w=900&q=85" alt="أجواء ألعاب ليلية" className="size-full object-cover opacity-75" data-testid="hero-feature-image" /><div className="absolute inset-0 bg-gradient-to-t from-[#090B0E] via-[#090B0E]/20 to-transparent" /><div className="absolute inset-x-5 bottom-5"><div className="mb-3 flex items-center gap-2 text-xs font-bold text-[#00FF66]" data-testid="hero-feature-label"><Flame className="size-3.5" /> اللعبة المختارة اليوم</div><div className="text-2xl font-black text-white" data-testid="hero-feature-title">Blox Fruits</div><div className="mt-1 text-xs text-slate-400" data-testid="hero-feature-meta">342,100 لاعب يستكشفون البحار الآن</div></div></div></div></motion.div></div></section>
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">{games.map((section) => <GameSectionBlock key={section.id} section={section} />)}</div><footer className="border-t border-[#1E2433] bg-[#07080A]" data-testid="site-footer"><div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-8 sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8"><div className="flex items-center gap-3"><LogoMark /><span className="text-sm font-bold text-slate-400" data-testid="footer-brand-copy">مختصر — اكتشف أكثر، ابحث أقل.</span></div><div className="flex items-center gap-2 text-xs text-slate-600" data-testid="footer-disclaimer"><Shield className="size-3.5" /> نموذج تجريبي ببيانات مختارة بعناية</div></div></footer>
  </main>;
}