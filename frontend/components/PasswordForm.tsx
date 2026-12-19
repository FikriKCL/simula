"use client";
import { useState, type FormEvent } from "react";
import { api, errorMessage } from "@/lib/api";

/** Ganti password akun sendiri (profil siswa, panel admin, dan gerbang password sementara). */
export function PasswordForm({ onDone, className = "grid gap-3 sm:grid-cols-3" }: { onDone?: () => void; className?: string }) {
  const [pw, setPw] = useState({ current: "", next: "", repeat: "" });
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (pw.next.length < 10) return setMsg({ ok: false, text: "Password baru minimal 10 karakter." });
    if (pw.next !== pw.repeat) return setMsg({ ok: false, text: "Ulangi password baru belum sama." });
    setBusy(true);
    setMsg(null);
    try {
      await api("/users/me/password", {
        method: "POST",
        body: JSON.stringify({ current_password: pw.current, new_password: pw.next }),
      });
      setPw({ current: "", next: "", repeat: "" });
      setMsg({ ok: true, text: "Password berhasil diganti." });
      onDone?.();
    } catch (err) {
      setMsg({ ok: false, text: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={submit} className={`mt-4 text-left ${className}`}>
      {([
        ["current", "Password lama / sementara", "current-password"],
        ["next", "Password baru (min. 10)", "new-password"],
        ["repeat", "Ulangi password baru", "new-password"],
      ] as const).map(([key, label, ac]) => (
        <label key={key} className="flex flex-col gap-1.5 text-sm font-extrabold">
          {label}
          <input
            type="password"
            required
            autoComplete={ac}
            value={pw[key]}
            onChange={(e) => setPw({ ...pw, [key]: e.target.value })}
            className="rounded-[12px] border-2 border-line bg-page px-3 py-2.5 font-semibold text-ink outline-none focus:border-brand"
          />
        </label>
      ))}
      {/* col-span-full, bukan col-span-3: di grid satu kolom (gerbang password) col-span-3 menambah kolom implisit dan form melebar keluar kartu */}
      <div className="col-span-full flex flex-wrap items-center gap-3">
        <button
          disabled={busy}
          className="cursor-pointer rounded-[12px] bg-brand px-5 py-2.5 font-heading text-sm font-extrabold text-white shadow-[0_3px_0_var(--red-shadow)] disabled:opacity-60"
        >
          {busy ? "Menyimpan…" : "Simpan password"}
        </button>
        {msg && (
          <p role={msg.ok ? "status" : "alert"} className={`text-sm font-bold ${msg.ok ? "text-sky-dark" : "text-brand"}`}>
            {msg.text}
          </p>
        )}
      </div>
    </form>
  );
}
