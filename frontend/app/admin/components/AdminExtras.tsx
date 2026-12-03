"use client";

import { useState, type FormEvent } from "react";
import { api, errorMessage } from "@/lib/api";
import type { Account, BankQuestion } from "../backend-types";

export type Run = (action: () => Promise<unknown>, message: string) => Promise<void>;

export const card =
  "bg-white dark:bg-slate-900 rounded-[20px] border-[1.5px] border-edge border-b-[3px] dark:border-slate-800 p-4 md:p-6";
export const btn =
  "inline-flex items-center justify-center rounded-[12px] border-[1.5px] border-b-[3px] px-3 py-1.5 text-xs font-extrabold cursor-pointer disabled:cursor-not-allowed disabled:opacity-50";
export const btnSoft = `${btn} border-edge dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-ink dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700`;
export const btnPrimary = `${btn} border-red-strong bg-red-strong text-white hover:opacity-90`;
export const field =
  "h-10 w-full rounded-[12px] border-[1.5px] border-edge dark:border-slate-700 bg-white dark:bg-slate-800 px-3 text-sm font-semibold outline-none focus:border-admin-blue";

export function ArchivedQuestions({ items, run }: { items: BankQuestion[]; run: Run }) {
  const [open, setOpen] = useState(false);
  if (!items.length) return null;
  return (
    <section className={card}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className="flex w-full items-center justify-between text-left cursor-pointer"
      >
        <h2 className="text-sm font-black text-navy dark:text-white">Arsip soal ({items.length})</h2>
        <span className="text-xs font-extrabold text-slate-muted">{open ? "Sembunyikan" : "Tampilkan"}</span>
      </button>
      {open && (
        <ul className="mt-3 divide-y divide-edge-soft dark:divide-slate-800">
          {items.map((q) => (
            <li key={q.id} className="flex items-center justify-between gap-3 py-2.5">
              <p className="min-w-0 text-sm font-semibold text-slate-ink dark:text-slate-200">{q.prompt}</p>
              <button
                type="button"
                className={btnSoft}
                onClick={() =>
                  run(
                    () => api(`/admin/quizzes/${q.quiz_id}/questions/${q.id}/active`, { method: "PATCH", body: JSON.stringify({ active: true }) }),
                    "Soal dipulihkan.",
                  ).catch(() => {})
                }
              >
                Pulihkan
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

const EMPTY = { display_name: "", username: "", password: "" };

export function AdminAccounts({ admins, meId, run }: { admins: Account[]; meId?: number; run: Run }) {
  const [form, setForm] = useState(EMPTY);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState("");

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!/^[a-z0-9_]{3,40}$/.test(form.username)) return setError("Username 3–40 karakter: huruf kecil, angka, atau _.");
    if (form.display_name.trim().length < 2) return setError("Nama minimal 2 karakter.");
    if (form.password.length < 10) return setError("Password minimal 10 karakter.");
    setError("");
    try {
      await run(
        () => api("/admin/users", { method: "POST", body: JSON.stringify({ ...form, display_name: form.display_name.trim(), role: "ADMIN" }) }),
        "Akun admin dibuat.",
      );
      setForm(EMPTY);
      setAdding(false);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  function toggle(a: Account) {
    if (a.active && !window.confirm(`Nonaktifkan ${a.display_name}? Akun ini tidak bisa masuk sampai diaktifkan lagi.`)) return;
    run(
      () => api(`/admin/users/${a.id}/active`, { method: "PATCH", body: JSON.stringify({ active: !a.active }) }),
      a.active ? "Akun admin dinonaktifkan." : "Akun admin diaktifkan.",
    ).catch(() => {});
  }

  return (
    <section className={card}>
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-black text-navy dark:text-white">Akun Admin Pusat</h2>
          <p className="text-xs font-semibold text-slate-muted">Akses penuh, termasuk persetujuan sertifikat. Pembina sekolah dikelola di menu Sekolah.</p>
        </div>
        {!adding && (
          <button type="button" className={btnPrimary} onClick={() => setAdding(true)}>
            Tambah admin
          </button>
        )}
      </div>
      {adding && (
        <form onSubmit={submit} noValidate className="mt-3 grid gap-2 md:grid-cols-3">
          <input aria-label="Nama" placeholder="Nama" className={field} value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} />
          <input aria-label="Username" placeholder="username" autoComplete="off" className={field} value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value.toLowerCase() })} />
          <input aria-label="Password awal" placeholder="Password awal (min. 10)" type="password" autoComplete="new-password" className={field} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          {error && <p role="alert" className="md:col-span-3 text-xs font-bold text-red-strong">{error}</p>}
          <div className="md:col-span-3 flex justify-end gap-2">
            <button type="button" className={btnSoft} onClick={() => { setAdding(false); setError(""); setForm(EMPTY); }}>Batal</button>
            <button className={btnPrimary}>Simpan</button>
          </div>
        </form>
      )}
      <ul className="mt-3 divide-y divide-edge-soft dark:divide-slate-800">
        {admins.map((a) => (
          <li key={a.id} className="flex items-center justify-between gap-3 py-2.5">
            <div className="min-w-0">
              <p className="text-sm font-extrabold text-slate-ink dark:text-slate-200">{a.display_name}</p>
              <p className="text-xs font-semibold text-slate-muted">@{a.username}{a.active ? "" : " · nonaktif"}</p>
            </div>
            {a.id === meId ? (
              <span className="text-xs font-extrabold text-slate-muted">Akun Anda</span>
            ) : (
              <button type="button" className={btnSoft} onClick={() => toggle(a)}>
                {a.active ? "Nonaktifkan" : "Aktifkan"}
              </button>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
