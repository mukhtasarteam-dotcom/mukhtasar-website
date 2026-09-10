import { useState, type ReactNode } from "react";
import { AtSign, Gamepad2, Mail, Menu, Music2, Play, X } from "lucide-react";
import { Link } from "react-router-dom";

const navigation = [
  { label: "الأكثر لعبًا الآن", href: "/#most-played", id: "most-played" },
  { label: "مابات الرعب", href: "/#horror", id: "horror" },
  { label: "لاعب ضد لاعب", href: "/#pvp", id: "pvp" },
  { label: "مابات المحاكاة", href: "/#simulation", id: "simulation" },
  { label: "أخبار Roblox", href: "/#news", id: "news" },
];

export function BrandMark({ suffix }: { suffix: string }) {
  return <div className="relative flex size-11 items-center justify-center rounded-xl bg-white text-[#130339] shadow-[0_10px_28px_rgba(0,0,0,0.18)]" data-testid={`brand-mark-${suffix}`}><Gamepad2 className="size-5" strokeWidth={2.2} /><span className="absolute -bottom-1 -left-1 size-3 rounded-full border-[3px] border-[#130339] bg-white" /></div>;
}

export function SiteShell({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  return <div className="min-h-screen bg-[#0B021D] text-white" dir="rtl">
    <header className="sticky top-0 z-50 border-b border-white/10 bg-[#130339]/95 backdrop-blur-xl" data-testid="site-header">
      <div className="mx-auto flex h-[76px] max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-3" data-testid="brand-home-link"><BrandMark suffix="header" /><span><strong className="block text-xl font-black tracking-tight" data-testid="brand-name">مختصر</strong><small className="block text-[9px] font-bold tracking-[0.22em] text-white/45" dir="ltr" data-testid="brand-tagline">MUKHTASAR · ROBLOX</small></span></Link>
        <nav className="hidden items-center gap-6 xl:flex" aria-label="التنقل الرئيسي" data-testid="desktop-navigation">{navigation.map((item) => <a key={item.id} href={item.href} className="text-sm font-bold text-white/65 transition-colors duration-200 hover:text-white" data-testid={`nav-${item.id}`}>{item.label}</a>)}</nav>
        <button type="button" onClick={() => setOpen((value) => !value)} className="flex size-11 items-center justify-center rounded-xl border border-white/15 bg-white/5 text-white transition-colors hover:bg-white/10 xl:hidden" aria-label="فتح القائمة" data-testid="mobile-menu-button">{open ? <X className="size-5" /> : <Menu className="size-5" />}</button>
      </div>
      {open && <nav className="border-t border-white/10 bg-[#130339] px-4 py-4 xl:hidden" aria-label="قائمة الهاتف" data-testid="mobile-navigation"><div className="mx-auto grid max-w-7xl gap-1">{navigation.map((item) => <a key={item.id} href={item.href} onClick={() => setOpen(false)} className="rounded-xl px-4 py-3 text-sm font-bold text-white/75 transition-colors hover:bg-white/10 hover:text-white" data-testid={`mobile-nav-${item.id}`}>{item.label}</a>)}</div></nav>}
    </header>
    {children}
    <footer className="border-t border-white/10 bg-[#130339]" data-testid="site-footer"><div className="mx-auto grid max-w-7xl gap-10 px-4 py-12 sm:px-6 md:grid-cols-3 lg:px-8"><div><div className="flex items-center gap-3"><BrandMark suffix="footer" /><span className="text-xl font-black" data-testid="footer-brand">مختصر</span></div><p className="mt-4 max-w-xs text-sm leading-7 text-white/55" data-testid="footer-description">وجهتك العربية لاكتشاف تجارب Roblox الحقيقية من المصدر الرسمي.</p></div><div><h2 className="text-sm font-black" data-testid="footer-social-title">تابع مختصر</h2><div className="mt-4 flex gap-3"><a href="https://tiktok.com/@mkhts_rr" target="_blank" rel="noreferrer" className="footer-social" aria-label="TikTok" data-testid="footer-tiktok-link"><Music2 className="size-4" /></a><a href="https://youtube.com/@mkhts_rr" target="_blank" rel="noreferrer" className="footer-social" aria-label="YouTube" data-testid="footer-youtube-link"><Play className="size-4" /></a><a href="https://instagram.com/mkhts_rr" target="_blank" rel="noreferrer" className="footer-social" aria-label="Instagram" data-testid="footer-instagram-link"><AtSign className="size-4" /></a></div></div><div><h2 className="text-sm font-black" data-testid="footer-contact-title">للتواصل والاستفسارات</h2><a href="mailto:contact.mokhtasar@gmail.com" className="mt-4 inline-flex items-center gap-2 text-sm text-white/65 transition-colors hover:text-white" data-testid="footer-email-link"><Mail className="size-4" /> contact.mokhtasar@gmail.com</a></div></div><div className="border-t border-white/10 px-4 py-5 text-center text-xs text-white/35" data-testid="footer-copyright">مختصر منصة مستقلة وليست تابعة لشركة Roblox.</div></footer>
  </div>;
}