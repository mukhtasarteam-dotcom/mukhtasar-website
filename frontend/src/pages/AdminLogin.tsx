import { useState, type FormEvent } from "react";
import { useMutation } from "@tanstack/react-query";
import { LockKeyhole } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { BrandMark } from "@/components/SiteShell";
import { loginAdmin } from "@/lib/mukhtasar";

export default function AdminLogin() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();
  const mutation = useMutation({ mutationFn: () => loginAdmin(email, password), onSuccess: () => navigate("/admin"), onError: () => toast.error("بيانات الدخول غير صحيحة") });
  const submit = (event: FormEvent) => { event.preventDefault(); mutation.mutate(); };
  return <main className="flex min-h-screen items-center justify-center bg-[#0B021D] px-4 text-white" dir="rtl" data-testid="admin-login-page"><div className="w-full max-w-md rounded-3xl border border-white/10 bg-[#130339] p-7 shadow-2xl sm:p-9"><div className="flex items-center gap-3"><BrandMark suffix="admin-login" /><div><h1 className="text-2xl font-black" data-testid="admin-login-title">لوحة إدارة مختصر</h1><p className="mt-1 text-xs text-white/40" data-testid="admin-login-subtitle">دخول خاص للمسؤولين المصرح لهم</p></div></div><div className="my-7 h-px bg-white/10" /><form onSubmit={submit} className="space-y-5" data-testid="admin-login-form"><label className="block"><span className="text-sm font-bold text-white/65" data-testid="admin-email-label">البريد الإلكتروني</span><input type="email" required value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="username" className="mt-2 h-12 w-full rounded-xl border border-white/15 bg-[#080117] px-4 text-sm outline-none focus:border-white/45" data-testid="admin-email-input" /></label><label className="block"><span className="text-sm font-bold text-white/65" data-testid="admin-password-label">كلمة المرور</span><input type="password" required minLength={10} value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="current-password" className="mt-2 h-12 w-full rounded-xl border border-white/15 bg-[#080117] px-4 text-sm outline-none focus:border-white/45" data-testid="admin-password-input" /></label><button type="submit" disabled={mutation.isPending} className="flex h-12 w-full items-center justify-center gap-2 rounded-xl bg-white text-sm font-black text-[#130339] transition-transform hover:-translate-y-0.5 disabled:opacity-50" data-testid="admin-login-submit"><LockKeyhole className="size-4" />{mutation.isPending ? "جارٍ التحقق..." : "دخول آمن"}</button></form><a href="/" className="mt-6 block text-center text-xs font-bold text-white/35 hover:text-white" data-testid="admin-return-home">العودة إلى الموقع</a></div></main>;
}