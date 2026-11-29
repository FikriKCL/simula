"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { api, errorMessage } from "@/lib/api";
import { Cross } from "@/components/Icons";

type Verified = { code: string; display_name: string; module_title: string; score: number; issued_at: string };

const input =
  "w-full rounded-[14px] border-2 border-ink bg-surface px-4 py-3 text-[15px] font-semibold uppercase text-ink outline-none placeholder:normal-case placeholder:text-muted focus:border-sky-dark focus:ring-4 focus:ring-sky-soft";

export default function VerifyForm({ initial }: { initial: string }) {
  const [code, setCode] = useState(initial);
  const [result, setResult] = useState<Verified | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(Boolean(initial));

  // Semua setState di callback promise, agar aman dipanggil dari effect
  function load(value: string) {
    return api<Verified>(`/certificates/verify/${encodeURIComponent(value.trim().toUpperCase())}`)
      .then((v) => setResult(v), (e: unknown) => setError(errorMessage(e)))
      .finally(() => setBusy(false));
  }

  // Tautan /sertifikat?kode=SIMULA-... langsung memeriksa kode
  useEffect(() => {
    if (initial) load(initial);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function submit(e: FormEvent) {
    e.preventDefault();
    if (!code.trim()) return;
    window.history.replaceState(null, "", `?kode=${encodeURIComponent(code.trim().toUpperCase())}`);
    setBusy(true);
    setError("");
    setResult(null);
    load(code);
  }

  return (
    <main className="min-h-screen bg-page px-6 pb-12 pt-10">
      <div className="mx-auto max-w-[560px]">
        <Link href="/" className="flex items-center gap-2 font-heading text-[30px] font-black leading-none tracking-[-1px] text-brand no-underline">
          <Cross size={26} />
          simula
        </Link>
        <h1 className="mt-8 font-heading text-[34px] font-black leading-tight text-ink">Cek keaslian sertifikat</h1>
        <p className="mt-2 text-sm font-semibold text-muted">Masukkan kode yang tercetak di bagian bawah sertifikat SIMULA.</p>

        <form onSubmit={submit} className="mt-5 grid gap-3 rounded-[26px] border-2 border-line bg-surface p-6 shadow-pop">
          <label className="grid gap-1.5">
            <span className="font-heading text-sm font-extrabold text-ink">Kode sertifikat</span>
            <input className={input} placeholder="SIMULA-…" value={code} onChange={(e) => setCode(e.target.value)} required />
          </label>
          <button
            disabled={busy}
            className="cursor-pointer rounded-[14px] bg-brand px-5 py-3 font-heading text-sm font-extrabold text-white shadow-[0_4px_0_var(--red-shadow)] disabled:opacity-60"
          >
            {busy ? "Memeriksa…" : "Periksa"}
          </button>
        </form>

        {error && (
          <p role="alert" className="mt-4 rounded-[14px] bg-brand-soft px-4 py-3 text-sm font-bold text-brand">
            {error}
          </p>
        )}
        {result && (
          <section aria-live="polite" className="mt-4 rounded-[20px] border-2 border-line bg-surface p-6">
            <p className="font-heading text-sm font-extrabold text-ink">✓ Sertifikat asli</p>
            <dl className="mt-3 grid grid-cols-[120px_1fr] gap-y-2 text-sm">
              <dt className="font-bold text-muted">Nama</dt>
              <dd className="font-extrabold text-ink">{result.display_name}</dd>
              <dt className="font-bold text-muted">Level</dt>
              <dd className="font-extrabold text-ink">{result.module_title}</dd>
              <dt className="font-bold text-muted">Nilai</dt>
              <dd className="font-extrabold text-ink">{result.score}/100</dd>
              <dt className="font-bold text-muted">Diterbitkan</dt>
              <dd className="font-extrabold text-ink">{new Date(result.issued_at).toLocaleDateString("id-ID")}</dd>
              <dt className="font-bold text-muted">Kode</dt>
              <dd className="font-mono text-xs font-bold text-ink">{result.code}</dd>
            </dl>
          </section>
        )}
      </div>
    </main>
  );
}
