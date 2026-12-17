"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { api, errorMessage, isStaff } from "@/lib/api";
import { Cross } from "@/components/Icons";
import { PikoMascot } from "@/components/PikoMascot";

const TOKEN_KEY = "simula-token";
const ALLOWED_NEXT = /^\/(dashboard|materi|profil|belajar|kuis|admin)(\/[^?]*)?$/;

/** Peserta (siswa) dan admin (Admin Pusat/pembina) masuk lewat halaman terpisah; backend menolak portal yang salah. */
export type Portal = "peserta" | "admin";
const COPY: Record<Portal, { title: string; card: string; bubble: string; forgot: string }> = {
  peserta: {
    title: "Selamat datang kembali di simula!",
    card: "Masuk ke Simula",
    bubble: "Halo! Yuk, masuk dan lanjutkan belajar bersama simula.",
    forgot: "Lupa password? Minta pembina atau admin SIMULA membuatkan password sementara.",
  },
  admin: {
    title: "Masuk Admin simula",
    card: "Masuk sebagai Admin Pusat atau Pembina",
    bubble: "Halo, Admin! Kelola sekolah, siswa, dan sertifikat dari sini.",
    forgot: "Lupa password? Hubungi Admin Pusat SIMULA.",
  },
};

const label = "font-heading text-sm font-extrabold text-ink";
const input =
  "w-full rounded-[14px] border-2 border-ink bg-surface px-4 py-3 text-[15px] font-semibold text-ink outline-none transition placeholder:text-muted focus:border-sky-dark focus:ring-4 focus:ring-sky-soft";

function EyeIcon({ off }: { off: boolean }) {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <circle cx="12" cy="12" r="3" stroke="currentColor" strokeWidth="2" />
      {off && (
        <path d="M4 4l16 16" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      )}
    </svg>
  );
}

function Sparkle({ className }: { className: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      aria-hidden="true"
      className={`absolute size-5 text-gold ${className}`}
    >
      <path
        d="M12 1c.8 6.2 4.8 10.2 11 11-6.2.8-10.2 4.8-11 11-.8-6.2-4.8-10.2-11-11 6.2-.8 10.2-4.8 11-11Z"
        fill="currentColor"
      />
    </svg>
  );
}

function Cloud({ className }: { className: string }) {
  return (
    <div aria-hidden="true" className={`absolute ${className}`}>
      <div className="h-9 w-24 rounded-full bg-white" />
      <div className="absolute -top-4 left-5 h-10 w-12 rounded-full bg-white" />
    </div>
  );
}

function HeroPanel({ bubble }: { bubble: string }) {
  return (
    <div aria-hidden="true" className="relative overflow-hidden max-[900px]:hidden">
      {/* Latar gelombang biru */}
      <svg
        viewBox="0 0 600 900"
        preserveAspectRatio="none"
        className="absolute inset-0 h-full w-full"
      >
        <path
          d="M130 0C40 150 210 270 100 430C0 590 130 760 0 900H600V0Z"
          fill="var(--blue-edge, #1e88e5)"
        />
        <path
          d="M150 0C70 150 235 270 125 430C25 590 155 760 25 900H600V0Z"
          fill="var(--sky-dark, #42a5f5)"
        />
      </svg>

      <Cloud className="right-[22%] top-[9%]" />
      <Cloud className="right-[4%] top-[34%] scale-75" />
      <Sparkle className="right-[10%] top-[16%]" />
      <Sparkle className="right-[2%] top-[24%]" />
      <Sparkle className="left-[22%] top-[46%] size-4" />

      {/* Maskot + balon kata */}
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <p className="mb-3 max-w-[260px] rounded-2xl border-2 border-line bg-white px-4 py-2.5 text-center text-sm font-bold leading-snug text-navy-2">
          {bubble}
        </p>
        <PikoMascot className="mx-auto h-auto w-[300px]" animated mood="idle"/>
      </div>
    </div>
  );
}

export default function LoginScreen({ portal }: { portal: Portal }) {
  const copy = COPY[portal];
  const isAdminPortal = portal === "admin";
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Already signed in (e.g. "/" redirects here): skip the form
  useEffect(() => {
    if (!sessionStorage.getItem(TOKEN_KEY)) return;
    let active = true;
    api<{ role: string }>("/users/me")
      .then((me) => {
        if (active) window.location.replace(isStaff(me.role) ? "/admin" : "/dashboard");
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const result = await api<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password, portal }),
      });
      sessionStorage.setItem(TOKEN_KEY, result.access_token);
      // ?next= hanya dipakai bila cocok dengan peran: admin tetap di area /admin,
      // akun lain tidak diarahkan ke /admin (mis. sesi habis di /dashboard lalu login sebagai admin)
      const isAdmin = isAdminPortal; // backend sudah memastikan peran cocok dengan portal
      const home = isAdmin ? "/admin" : "/dashboard";
      const next = new URLSearchParams(window.location.search).get("next") || home;
      const fitsRole = /^\/admin(\/|$)/.test(next) === isAdmin;
      window.location.assign(ALLOWED_NEXT.test(next) && fitsRole ? next : home);
    } catch (err) {
      setError(errorMessage(err));
      setBusy(false);
    }
  }

  return (
    <div className="grid min-h-screen grid-cols-2 bg-page max-[900px]:grid-cols-1">
      {/* Kiri: form */}
      <main className="relative px-6 pb-12 pt-24 max-[900px]:pt-20 min-[901px]:pl-[18%]">
        <Link
          href="/"
          aria-label="Simula, ke beranda"
          className="absolute left-6 top-8 flex items-center gap-2 font-heading text-[30px] font-black leading-none tracking-[-1px] text-brand no-underline min-[901px]:left-[10%]"
        >
          <Cross size={26} />
          simula
        </Link>

        <h1 className="max-w-[520px] font-heading text-[44px] font-black leading-[1.05] text-ink max-[560px]:text-[34px]">
          {copy.title}
        </h1>

        <section className="mt-6 w-full max-w-[520px] rounded-[26px] border-2 border-line bg-surface p-8 shadow-pop">
          <h2 className="font-heading text-[22px] font-extrabold text-ink">
            {copy.card}
          </h2>

          <form onSubmit={submit} className="mt-3 grid gap-3.5">
            <label className="grid gap-1.5">
              <span className={label}>Username atau email</span>
              <input
                autoComplete="username"
                placeholder="Masukkan username atau email"
                className={input}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </label>

            <label className="grid gap-1.5">
              <span className={label}>Password</span>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  placeholder="Masukkan Password"
                  className={`${input} pr-12`}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label={showPassword ? "Sembunyikan password" : "Tampilkan password"}
                  aria-pressed={showPassword}
                  className="absolute right-3 top-1/2 -translate-y-1/2 cursor-pointer text-ink"
                >
                  <EyeIcon off={showPassword} />
                </button>
              </div>
            </label>

            {error && (
              <p
                role="alert"
                className="rounded-[14px] bg-brand-soft px-3.5 py-2.5 text-sm font-bold text-brand"
              >
                {error}
              </p>
            )}

            <button
              disabled={busy}
              className="mt-2 cursor-pointer rounded-[14px] bg-brand px-5 py-3 font-heading text-sm font-extrabold text-white shadow-[0_4px_0_var(--red-shadow)] transition active:translate-y-1 active:shadow-none disabled:cursor-not-allowed disabled:opacity-60"
            >
              {busy ? "Memproses…" : "Masuk"}
            </button>
          </form>

          {!isAdminPortal && (
            <p className="mt-4 text-center text-sm font-semibold text-muted">
              Belum punya akun?{" "}
              <Link href="/daftar" className="font-extrabold text-brand underline">
                Daftar
              </Link>
            </p>
          )}
          <p className="mt-2 text-center text-xs font-semibold text-muted">{copy.forgot}</p>
          <p className="mt-4 border-t-2 border-line pt-4 text-center text-sm font-semibold text-muted">
            {isAdminPortal ? "Peserta PMR? " : "Admin Pusat atau pembina? "}
            <Link href={isAdminPortal ? "/login" : "/admin/login"} className="font-extrabold text-brand underline">
              {isAdminPortal ? "Masuk sebagai peserta" : "Masuk di halaman admin"}
            </Link>
          </p>
        </section>
      </main>

      {/* Kanan: ilustrasi */}
      <HeroPanel bubble={copy.bubble} />
    </div>
  );
}