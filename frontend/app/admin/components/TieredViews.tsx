"use client";

/*
 * Admin bertingkat: tampilan untuk Admin Pusat (ADMIN) dan Admin Cabang/pembina (INSTRUCTOR).
 * Pembatasan per sekolah dilakukan server; di sini pembina hanya tidak diberi pilihan sekolah.
 */

import { useEffect, useState, type FormEvent } from "react";
import { api, assetUrl, downloadFile, errorMessage, type CertificateStatus, type School, type StaffRole } from "@/lib/api";
import type { Account, Member, Page } from "../backend-types";
import { btnPrimary, btnSoft, card, field, type Run } from "./AdminExtras";

const muted = "text-xs font-semibold text-slate-muted dark:text-slate-400";
const title = "text-sm font-black text-navy dark:text-white";
const badge = "inline-flex rounded-full px-2 py-0.5 text-[11px] font-extrabold";
const STATUS_LABEL: Record<CertificateStatus, string> = { PENDING: "Menunggu", APPROVED: "Disetujui", REJECTED: "Ditolak" };
const STATUS_STYLE: Record<CertificateStatus, string> = {
  PENDING: "bg-amber-tint text-navy",
  APPROVED: "bg-sky-tint text-admin-blue",
  REJECTED: "bg-red-tint text-red-strong",
};
const today = () => new Date().toISOString().slice(0, 10).replaceAll("-", "");

/** Muat data API; `key` berubah = muat ulang. */
function useApi<T>(path: string | null, key = 0) {
  const [state, setState] = useState<{ path: string | null; key: number; data: T | null; error: string }>({
    path: null, key: -1, data: null, error: "",
  });
  useEffect(() => {
    if (!path) return;
    let active = true;
    api<T>(path)
      .then((data) => active && setState({ path, key, data, error: "" }))
      .catch((e) => active && setState({ path, key, data: null, error: errorMessage(e) }));
    return () => {
      active = false;
    };
  }, [path, key]);
  const current = state.path === path && state.key === key;
  return { data: current ? state.data : null, error: current ? state.error : "", loading: !!path && !current };
}

function Notice({ error, loading }: { error?: string; loading?: boolean }) {
  if (error) return <p role="alert" className="mt-3 text-xs font-bold text-red-strong">{error}</p>;
  if (loading) return <p role="status" className={`mt-3 ${muted}`}>Memuat…</p>;
  return null;
}

/** Admin Pusat memilih satu sekolah (atau semua); pembina tidak melihat pilihan ini. */
function SchoolPicker({ schools, value, onChange, allLabel = "Semua sekolah" }: {
  schools: School[]; value: string; onChange: (v: string) => void; allLabel?: string;
}) {
  return (
    <select aria-label="Sekolah" className={`${field} md:w-64`} value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">{allLabel}</option>
      {schools.map((s) => (
        <option key={s.id} value={s.id}>{s.name}{s.active === false ? " (dikunci)" : ""}</option>
      ))}
    </select>
  );
}

/** Sekolah wewenang akun staf: Admin Pusat semua, pembina hanya yang diberikan Admin Pusat. */
export function useSchools(enabled: boolean, key = 0) {
  return useApi<School[]>(enabled ? "/school/schools" : null, key).data ?? [];
}

type Credential = { display_name: string; username: string; temporary_password: string };

/** Password sementara hanya ditampilkan sekali; pembina menyerahkannya langsung ke siswa. */
function Credentials({ items, onClose }: { items: Credential[]; onClose: () => void }) {
  if (!items.length) return null;
  const text = items.map((c) => `${c.display_name}\t${c.username}\t${c.temporary_password}`).join("\n");
  return (
    <div role="status" className="mt-3 rounded-[14px] border-[1.5px] border-admin-sky bg-sky-wash dark:bg-slate-800/60 p-3">
      <p className="text-xs font-extrabold text-navy dark:text-white">
        Password sementara ({items.length} akun). Simpan sekarang: tidak bisa dilihat lagi setelah ditutup.
      </p>
      <ul className="mt-2 max-h-48 overflow-auto text-xs font-semibold text-slate-ink dark:text-slate-200">
        {items.map((c) => (
          <li key={c.username} className="py-0.5">
            {c.display_name} · <span className="font-mono">@{c.username}</span> · <span className="font-mono">{c.temporary_password}</span>
          </li>
        ))}
      </ul>
      <div className="mt-2 flex gap-2">
        <button type="button" className={btnSoft} onClick={() => navigator.clipboard?.writeText(text)}>Salin semua</button>
        <button type="button" className={btnSoft} onClick={onClose}>Tutup</button>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Pembina dan sekolah (Admin Pusat)                                   */
/* ------------------------------------------------------------------ */

const NEW_INSTRUCTOR = { display_name: "", username: "", email: "", password: "", school_id: "" };
const schoolIdsOf = (a: Account) => a.school_ids ?? (a.school_id ? [a.school_id] : []);

/** Simpan seluruh daftar sekolah pembina (kosong = belum ditempatkan). */
function placeInstructor(run: Run, a: Account, ids: number[], message: string) {
  return run(() => api(`/admin/users/${a.id}/schools`, { method: "PUT", body: JSON.stringify({ school_ids: ids }) }), message);
}

function toggleInstructor(run: Run, a: Account) {
  if (a.active && !window.confirm(`Nonaktifkan ${a.display_name}? Pembina ini tidak bisa masuk sampai diaktifkan lagi.`)) return;
  run(() => api(`/admin/users/${a.id}/active`, { method: "PATCH", body: JSON.stringify({ active: !a.active }) }),
    a.active ? "Pembina dinonaktifkan." : "Pembina diaktifkan.").catch(() => {});
}

/** Halaman Pembina (Admin Pusat): buat akun pembina, lalu tentukan sekolah tempat ia ditugaskan. */
export function InstructorsView({ instructors, run }: { instructors: Account[]; run: Run }) {
  const { data: schools, error, loading } = useApi<School[]>("/schools?limit=100");
  const [form, setForm] = useState(NEW_INSTRUCTOR);
  const [formError, setFormError] = useState("");
  const [editing, setEditing] = useState<{ id: number; ids: number[] } | null>(null);
  const [editError, setEditError] = useState("");
  const [query, setQuery] = useState("");
  const schoolName = (id: number) => schools?.find((s) => s.id === id)?.name ?? `Sekolah #${id}`;

  async function create(e: FormEvent) {
    e.preventDefault();
    if (form.display_name.trim().length < 2) return setFormError("Nama minimal 2 karakter.");
    if (!/^[a-z0-9_]{3,40}$/.test(form.username)) return setFormError("Username 3–40 karakter: huruf kecil, angka, atau _.");
    if (form.password.length < 10) return setFormError("Password minimal 10 karakter.");
    setFormError("");
    try {
      await run(() => api("/admin/users", {
        method: "POST",
        body: JSON.stringify({
          display_name: form.display_name.trim(), username: form.username, password: form.password,
          email: form.email.trim() || null, role: "INSTRUCTOR", school_id: form.school_id ? Number(form.school_id) : null,
        }),
      }), form.school_id ? "Pembina dibuat dan ditempatkan." : "Pembina dibuat. Tempatkan di sekolah lewat tombol Atur sekolah.");
      setForm(NEW_INSTRUCTOR);
    } catch (err) {
      setFormError(errorMessage(err));
    }
  }

  function save(a: Account) {
    if (!editing) return;
    if (!editing.ids.length && !window.confirm(`Lepas ${a.display_name} dari semua sekolah? Pembina ini tidak bisa mengelola siswa sampai ditempatkan lagi.`)) return;
    setEditError("");
    placeInstructor(run, a, editing.ids, "Sekolah pembina disimpan.")
      .then(() => setEditing(null))
      .catch((err) => setEditError(errorMessage(err)));
  }

  const q = query.trim().toLowerCase();
  const shown = instructors.filter((a) => !q || `${a.display_name} ${a.username} ${a.email ?? ""}`.toLowerCase().includes(q));
  return (
    <div className="space-y-4">
      <section className={card}>
        <h2 className={title}>Buat pembina</h2>
        <p className={muted}>Sekolah boleh dikosongkan lalu diatur nanti, di sini atau di halaman Sekolah. Pembina wajib mengganti password awal saat pertama masuk lewat halaman Masuk Admin.</p>
        <form onSubmit={create} noValidate className="mt-3 grid gap-2 md:grid-cols-3">
          <input aria-label="Nama pembina" placeholder="Nama pembina" className={field} value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} />
          <input aria-label="Username pembina" placeholder="username" autoComplete="off" className={field} value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value.toLowerCase() })} />
          <input aria-label="Email pembina" type="email" placeholder="Email (opsional)" autoComplete="off" className={field} value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input aria-label="Password awal pembina" type="password" autoComplete="new-password" placeholder="Password awal (min. 10)" className={field} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <select aria-label="Sekolah pembina" className={field} value={form.school_id} onChange={(e) => setForm({ ...form, school_id: e.target.value })}>
            <option value="">Tempatkan nanti</option>
            {(schools ?? []).filter((s) => s.active !== false).map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
          <button className={btnPrimary}>Buat pembina</button>
          {formError && <p role="alert" className="md:col-span-3 text-xs font-bold text-red-strong">{formError}</p>}
        </form>
        <Notice error={error} loading={loading} />
      </section>

      <section className={card}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className={title}>Daftar pembina ({instructors.length})</h2>
          <input aria-label="Cari pembina" placeholder="Cari nama, username, email…" className={`${field} md:w-64`} value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
        {!shown.length && <p className={`mt-3 ${muted}`}>{instructors.length ? "Tidak ada pembina yang cocok." : "Belum ada pembina."}</p>}
        <ul className="mt-2 divide-y divide-edge-soft dark:divide-slate-800">
          {shown.map((a) => {
            const ids = schoolIdsOf(a);
            const open = editing?.id === a.id;
            return (
              <li key={a.id} className="py-2.5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-extrabold text-slate-ink dark:text-slate-200">
                      {a.display_name} <span className={muted}>@{a.username}{a.email ? ` · ${a.email}` : ""}</span>{" "}
                      {!a.active && <span className={`${badge} bg-red-tint text-red-strong`}>Nonaktif</span>}
                    </p>
                    <p className={muted}>{ids.length ? ids.map(schoolName).join(", ") : "Belum ditempatkan di sekolah"}</p>
                  </div>
                  <div className="flex gap-2">
                    <button type="button" className={btnSoft} aria-expanded={open}
                      onClick={() => { setEditError(""); setEditing(open ? null : { id: a.id, ids }); }}>
                      Atur sekolah
                    </button>
                    <button type="button" className={btnSoft} onClick={() => toggleInstructor(run, a)}>{a.active ? "Nonaktifkan" : "Aktifkan"}</button>
                  </div>
                </div>
                {open && (
                  <fieldset className="mt-2 rounded-[14px] border-[1.5px] border-edge-soft dark:border-slate-700 p-3">
                    <legend className="px-1 text-xs font-extrabold text-navy dark:text-white">Sekolah tempat {a.display_name} ditugaskan</legend>
                    <div className="grid gap-1 sm:grid-cols-2">
                      {(schools ?? []).map((o) => (
                        <label key={o.id} className="flex items-center gap-2 text-xs font-semibold text-slate-ink dark:text-slate-200">
                          <input type="checkbox" checked={editing.ids.includes(o.id)}
                            onChange={(e) => setEditing({ id: a.id, ids: e.target.checked ? [...editing.ids, o.id] : editing.ids.filter((x) => x !== o.id) })} />
                          {o.name}{o.active === false ? " (dikunci)" : ""}
                        </label>
                      ))}
                    </div>
                    {editError && <p role="alert" className="mt-2 text-xs font-bold text-red-strong">{editError}</p>}
                    <div className="mt-2 flex justify-end gap-2">
                      <button type="button" className={btnSoft} onClick={() => setEditing(null)}>Batal</button>
                      <button type="button" className={btnPrimary} onClick={() => save(a)}>Simpan sekolah</button>
                    </div>
                  </fieldset>
                )}
              </li>
            );
          })}
        </ul>
      </section>
    </div>
  );
}

/** Halaman Sekolah (Admin Pusat): kelola sekolah dan pilih pembina (dari halaman Pembina) yang ditempatkan di tiap sekolah. */
export function SchoolsView({ instructors, run, onGoto }: { instructors: Account[]; run: Run; onGoto: () => void }) {
  const [version, setVersion] = useState(0);
  const { data: schools, error, loading } = useApi<School[]>("/schools?limit=100", version);
  const [form, setForm] = useState({ name: "", city: "" });
  const [formError, setFormError] = useState("");
  const refresh = () => setVersion((v) => v + 1);

  async function addSchool(e: FormEvent) {
    e.preventDefault();
    if (form.name.trim().length < 2) return setFormError("Nama sekolah minimal 2 karakter.");
    setFormError("");
    try {
      await run(() => api("/schools", { method: "POST", body: JSON.stringify({ name: form.name.trim(), city: form.city.trim() || null }) }), "Sekolah ditambahkan.");
      setForm({ name: "", city: "" });
      refresh();
    } catch (err) {
      setFormError(errorMessage(err));
    }
  }

  function lock(s: School) {
    const locking = s.active !== false;
    if (locking && !window.confirm(`Kunci ${s.name}? Semua pembina sekolah ini tidak bisa masuk dan sekolah hilang dari form daftar. Siswa tetap bisa belajar.`)) return;
    run(() => api(`/schools/${s.id}`, { method: "PATCH", body: JSON.stringify({ active: !locking }) }), locking ? "Sekolah dikunci." : "Kunci sekolah dibuka.")
      .then(refresh)
      .catch(() => {});
  }

  function place(s: School, value: string) {
    const a = instructors.find((x) => x.id === Number(value));
    if (!a) return;
    placeInstructor(run, a, [...schoolIdsOf(a), s.id], `${a.display_name} ditempatkan di ${s.name}.`).catch(() => {});
  }

  function release(s: School, a: Account) {
    if (!window.confirm(`Lepas ${a.display_name} dari ${s.name}? Pembina ini tidak bisa lagi mengelola siswa sekolah ini.`)) return;
    placeInstructor(run, a, schoolIdsOf(a).filter((x) => x !== s.id), `${a.display_name} dilepas dari ${s.name}.`).catch(() => {});
  }

  return (
    <div className="space-y-4">
      <section className={card}>
        <h2 className={title}>Sekolah</h2>
        <p className={muted}>Setiap siswa terikat ke satu sekolah. Pilih pembina untuk tiap sekolah dari daftar di halaman Pembina; satu pembina boleh ditugaskan di beberapa sekolah. Mengunci sekolah mencabut akses pembina ke sekolah itu.</p>
        <form onSubmit={addSchool} noValidate className="mt-3 grid gap-2 md:grid-cols-[1fr_200px_auto]">
          <input aria-label="Nama sekolah" placeholder="Nama sekolah" className={field} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <input aria-label="Kota" placeholder="Kota (opsional)" className={field} value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          <button className={btnPrimary}>Tambah sekolah</button>
        </form>
        {formError && <p role="alert" className="mt-2 text-xs font-bold text-red-strong">{formError}</p>}
        <Notice error={error} loading={loading} />
      </section>

      {(schools ?? []).map((s) => {
        const mine = instructors.filter((a) => schoolIdsOf(a).includes(s.id));
        const others = instructors.filter((a) => !schoolIdsOf(a).includes(s.id));
        return (
          <section key={s.id} className={card}>
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h3 className={title}>
                  {s.name}{" "}
                  {s.active === false && <span className={`${badge} bg-red-tint text-red-strong`}>Dikunci</span>}
                </h3>
                <p className={muted}>{s.city || "Kota belum diisi"} · {mine.length} pembina</p>
              </div>
              <div className="flex flex-wrap gap-2">
                {others.length > 0 ? (
                  <select aria-label={`Tempatkan pembina di ${s.name}`} className={`${field} md:w-56`} value="" onChange={(e) => place(s, e.target.value)}>
                    <option value="">Tempatkan pembina…</option>
                    {others.map((a) => (
                      <option key={a.id} value={a.id}>
                        {a.display_name} (@{a.username}){schoolIdsOf(a).length ? "" : " · belum ditempatkan"}{a.active ? "" : " · nonaktif"}
                      </option>
                    ))}
                  </select>
                ) : (
                  <button type="button" className={btnSoft} onClick={onGoto}>Buat pembina</button>
                )}
                <button type="button" className={btnSoft} onClick={() => lock(s)}>{s.active === false ? "Buka kunci" : "Kunci"}</button>
              </div>
            </div>
            {mine.length > 0 && (
              <ul className="mt-2 divide-y divide-edge-soft dark:divide-slate-800">
                {mine.map((a) => (
                  <li key={a.id} className="flex flex-wrap items-center justify-between gap-3 py-2">
                    <span className="text-sm font-semibold text-slate-ink dark:text-slate-200">
                      {a.display_name} <span className={muted}>@{a.username}{a.active ? "" : " · nonaktif"}
                        {schoolIdsOf(a).length > 1 ? ` · ${schoolIdsOf(a).length} sekolah` : ""}</span>
                    </span>
                    <button type="button" className={btnSoft} aria-label={`Lepas ${a.display_name} dari ${s.name}`} onClick={() => release(s, a)}>Lepas</button>
                  </li>
                ))}
              </ul>
            )}
          </section>
        );
      })}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Siswa per sekolah (pembina; Admin Pusat dengan pilihan sekolah)     */
/* ------------------------------------------------------------------ */

const PAGE = 50;

export function StudentsView({ role, schools, notify }: { role: StaffRole; schools: School[]; notify: (m: string) => void }) {
  // Admin Pusat dan pembina beberapa sekolah memilih sekolah tujuan.
  const central = role === "ADMIN" || schools.length > 1;
  const [schoolId, setSchoolId] = useState("");
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [version, setVersion] = useState(0);
  const params = new URLSearchParams({ q, limit: String(PAGE), offset: String(offset) });
  if (central && schoolId) params.set("school_id", schoolId);
  const { data, error, loading } = useApi<Page<Member>>(`/school/members?${params}`, version);
  const [form, setForm] = useState({ display_name: "", username: "", email: "" });
  const [credentials, setCredentials] = useState<Credential[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const refresh = () => setVersion((v) => v + 1);
  const target = central ? (schoolId ? `?school_id=${schoolId}` : "") : "";

  async function act<T>(action: () => Promise<T>, done: string) {
    setBusy(true);
    setMessage("");
    try {
      const result = await action();
      notify(done);
      refresh();
      return result;
    } catch (err) {
      setMessage(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function addStudent(e: FormEvent) {
    e.preventDefault();
    if (central && !schoolId) return setMessage("Pilih sekolah tujuan dulu.");
    if (form.display_name.trim().length < 2) return setMessage("Nama minimal 2 karakter.");
    const body = {
      display_name: form.display_name.trim(),
      username: form.username.trim() || null,
      email: form.email.trim() || null,
      ...(central ? { school_id: Number(schoolId) } : {}),
    };
    const created = await act(() => api<Credential>("/school/students", { method: "POST", body: JSON.stringify(body) }), "Siswa didaftarkan.");
    if (created) {
      setCredentials([created]);
      setForm({ display_name: "", username: "", email: "" });
    }
  }

  async function importFile(file: File | undefined) {
    if (!file) return;
    if (central && !schoolId) return setMessage("Pilih sekolah tujuan dulu.");
    const body = new FormData();
    body.append("file", file);
    const result = await act(() => api<{ created: Credential[] }>(`/school/students/import${target}`, { method: "POST", body }), "Impor siswa selesai.");
    if (result) setCredentials(result.created);
  }

  function decide(m: Member, status: "APPROVED" | "REJECTED") {
    if (status === "REJECTED" && !window.confirm(`Tolak pendaftaran ${m.display_name}? Siswa ini tidak bisa masuk sampai diaktifkan lagi.`)) return;
    act(() => api(`/school/students/${m.id}/registration`, { method: "PATCH", body: JSON.stringify({ status }) }),
      status === "APPROVED" ? "Pendaftaran disetujui." : "Pendaftaran ditolak.");
  }

  function toggle(m: Member) {
    if (m.active && !window.confirm(`Nonaktifkan ${m.display_name}? Siswa ini tidak bisa masuk sampai diaktifkan lagi.`)) return;
    act(() => api(`/school/students/${m.id}/active`, { method: "PATCH", body: JSON.stringify({ active: !m.active }) }),
      m.active ? "Siswa dinonaktifkan." : "Siswa diaktifkan.");
  }

  async function reset(m: Member) {
    if (!window.confirm(`Buat password sementara untuk ${m.display_name}? Password lama tidak bisa dipakai lagi.`)) return;
    const r = await act(() => api<{ temporary_password: string }>(`/school/students/${m.id}/password`, { method: "POST" }), "Password sementara dibuat.");
    if (r) setCredentials([{ display_name: m.display_name, username: m.username, temporary_password: r.temporary_password }]);
  }

  const items = data?.items ?? [];
  return (
    <div className="space-y-4">
      <section className={card}>
        <h2 className={title}>Daftarkan siswa</h2>
        <p className={muted}>
          Username dibuat otomatis bila kosong. Password sementara ditampilkan sekali; siswa bisa menggantinya di Profil.
          {central && " Pilih satu sekolah untuk mendaftarkan atau mengimpor siswa."}
        </p>
        {central && (
          <div className="mt-3"><SchoolPicker schools={schools} value={schoolId} onChange={(v) => { setSchoolId(v); setOffset(0); setMessage(""); }} allLabel="Semua sekolah" /></div>
        )}
        <form onSubmit={addStudent} noValidate className="mt-3 grid gap-2 md:grid-cols-[1fr_180px_1fr_auto]">
          <input aria-label="Nama siswa" placeholder="Nama siswa" className={field} value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} />
          <input aria-label="Username (opsional)" placeholder="username (opsional)" autoComplete="off" className={field} value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value.toLowerCase() })} />
          <input aria-label="Email (opsional)" type="email" placeholder="email (opsional)" className={field} value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <button className={btnPrimary} disabled={busy}>Daftarkan</button>
        </form>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <label className={`${btnSoft} relative`}>
            Impor dari Excel (.xlsx)
            <input type="file" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" className="absolute inset-0 opacity-0 cursor-pointer"
              disabled={busy} onChange={(e) => { importFile(e.target.files?.[0]); e.target.value = ""; }} />
          </label>
          <span className={muted}>Baris 1: kolom Nama (wajib), Username, Email. Maks. 200 siswa; bila ada baris salah, tidak ada yang disimpan.</span>
        </div>
        {message && <p role="alert" className="mt-2 text-xs font-bold text-red-strong">{message}</p>}
        <Credentials items={credentials} onClose={() => setCredentials([])} />
      </section>

      <section className={card}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className={title}>Siswa ({data?.total ?? 0})</h2>
          <input aria-label="Cari siswa" placeholder="Cari nama, username, email…" className={`${field} md:w-72`} value={q} onChange={(e) => { setQ(e.target.value); setOffset(0); }} />
        </div>
        <Notice error={error} loading={loading} />
        {!loading && !error && !items.length && <p className={`mt-3 ${muted}`}>Belum ada siswa.</p>}
        <ul className="mt-2 divide-y divide-edge-soft dark:divide-slate-800">
          {items.map((m) => (
            <li key={m.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5">
              <div className="min-w-0">
                <p className="text-sm font-extrabold text-slate-ink dark:text-slate-200">
                  {m.display_name}{" "}
                  {m.registration_status === "PENDING" && <span className={`${badge} bg-amber-tint text-navy`}>Menunggu persetujuan</span>}
                  {m.registration_status === "REJECTED" && <span className={`${badge} bg-red-tint text-red-strong`}>Ditolak</span>}
                  {!m.active && m.registration_status === "APPROVED" && <span className={`${badge} bg-slate-100 text-slate-muted`}>Nonaktif</span>}
                </p>
                <p className={muted}>@{m.username} · progres {m.total_progress}%</p>
              </div>
              <div className="flex flex-wrap gap-2">
                {m.registration_status === "PENDING" ? (
                  <>
                    <button type="button" className={btnPrimary} disabled={busy} onClick={() => decide(m, "APPROVED")}>Setujui</button>
                    <button type="button" className={btnSoft} disabled={busy} onClick={() => decide(m, "REJECTED")}>Tolak</button>
                  </>
                ) : (
                  <>
                    <button type="button" className={btnSoft} disabled={busy} onClick={() => reset(m)}>Reset password</button>
                    {m.registration_status === "REJECTED"
                      // Aktifkan saja tidak cukup: login tetap ditolak selama status pendaftaran REJECTED.
                      ? <button type="button" className={btnPrimary} disabled={busy} onClick={() => decide(m, "APPROVED")}>Setujui</button>
                      : <button type="button" className={btnSoft} disabled={busy} onClick={() => toggle(m)}>{m.active ? "Nonaktifkan" : "Aktifkan"}</button>}
                  </>
                )}
              </div>
            </li>
          ))}
        </ul>
        {(data?.total ?? 0) > PAGE && (
          <div className="mt-3 flex items-center justify-end gap-2">
            <button type="button" className={btnSoft} disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>Sebelumnya</button>
            <span className={muted}>{offset + 1}–{Math.min(offset + PAGE, data?.total ?? 0)} dari {data?.total}</span>
            <button type="button" className={btnSoft} disabled={offset + PAGE >= (data?.total ?? 0)} onClick={() => setOffset(offset + PAGE)}>Berikutnya</button>
          </div>
        )}
      </section>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Template sertifikat (Admin Pusat saja)                              */
/* ------------------------------------------------------------------ */

type TemplateLook = { name_y: number; font_size: number; color: string; show_details: boolean };
type TemplateInfo = { template: boolean; image_url: string | null; warning?: string | null; settings: TemplateLook };

/** Unggah gambar template; nama akun siswa ditulis otomatis di posisi yang diatur. */
function CertificateTemplate({ notify }: { notify: (m: string) => void }) {
  const [version, setVersion] = useState(0);
  const { data, error } = useApi<TemplateInfo>("/admin/certificate-template", version);
  const [draft, setDraft] = useState<TemplateLook | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const look = draft ?? data?.settings;

  async function act(action: () => Promise<unknown>, done: string) {
    setBusy(true);
    setMessage("");
    try {
      await action();
      notify(done);
      setDraft(null);
      setVersion((v) => v + 1);
    } catch (err) {
      setMessage(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  function upload(file: File | undefined) {
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    act(() => api("/admin/certificate-template", { method: "POST", body }), "Template sertifikat diunggah.");
  }

  function remove() {
    if (!window.confirm("Hapus template? Sertifikat kembali memakai desain bawaan SIMULA.")) return;
    act(() => api("/admin/certificate-template", { method: "DELETE" }), "Template dihapus.");
  }

  return (
    <section className={card}>
      <h2 className={title}>Template sertifikat</h2>
      <p className={muted}>
        Unggah desain sertifikat mendatar (PDF halaman pertama, atau gambar PNG/JPG/WebP mis. A4 3508×2480 piksel) dengan ruang
        kosong untuk nama. File Word disimpan sebagai PDF dulu. Nama akun siswa ditulis otomatis; kode verifikasi kecil selalu
        dicetak di tepi bawah. Template bisa diganti kapan saja; tanpa template dipakai desain bawaan SIMULA.
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <label className={`${btnSoft} relative`}>
          {data?.template ? "Ganti template" : "Unggah template"}
          <input type="file" accept="application/pdf,.pdf,image/png,image/jpeg,image/webp,.docx" disabled={busy}
            className="absolute inset-0 opacity-0 cursor-pointer" onChange={(e) => { upload(e.target.files?.[0]); e.target.value = ""; }} />
        </label>
        <button type="button" className={btnSoft} disabled={busy}
          onClick={() => act(() => downloadFile("/admin/certificate-template/preview", "contoh-sertifikat.pdf"), "Contoh PDF diunduh.")}>
          Unduh contoh PDF
        </button>
        {data?.template && <button type="button" className={btnSoft} disabled={busy} onClick={remove}>Hapus template</button>}
      </div>
      {data?.warning && <p role="alert" className="mt-3 rounded-[12px] bg-amber-tint px-3 py-2 text-xs font-bold text-amber-ink">{data.warning}</p>}
      {data?.template && look && (
        <div className="mt-3 grid gap-3 md:grid-cols-[1fr_260px]">
          <div className="relative overflow-hidden rounded-[12px] border border-edge-soft bg-white dark:border-slate-700" style={{ containerType: "inline-size", aspectRatio: "297 / 210" }}>
            {/* eslint-disable-next-line @next/next/no-img-element -- gambar unggahan dari API; A4 + contain = sama dengan PDF */}
            <img src={assetUrl(data.image_url)} alt="Template sertifikat" className="block h-full w-full object-contain" />
            <p aria-hidden className="absolute inset-x-0 -translate-y-1/2 text-center font-black"
              style={{ top: `${look.name_y}%`, color: look.color, fontSize: `calc(${look.font_size} / 842 * 100cqw)` }}>
              Nama Siswa Contoh
            </p>
          </div>
          <div className="grid content-start gap-2">
            <label className={muted}>Posisi nama dari atas: {look.name_y}%
              <input type="range" min={5} max={95} step={0.5} value={look.name_y} className="w-full"
                onChange={(e) => setDraft({ ...look, name_y: Number(e.target.value) })} />
            </label>
            <label className={muted}>Ukuran huruf: {look.font_size} pt
              <input type="range" min={12} max={96} value={look.font_size} className="w-full"
                onChange={(e) => setDraft({ ...look, font_size: Number(e.target.value) })} />
            </label>
            <label className={`${muted} flex items-center gap-2`}>Warna nama
              <input type="color" value={look.color} onChange={(e) => setDraft({ ...look, color: e.target.value })} />
            </label>
            <label className={`${muted} flex items-center gap-2`}>
              <input type="checkbox" checked={look.show_details} onChange={(e) => setDraft({ ...look, show_details: e.target.checked })} />
              Tulis level, nilai, dan tanggal di bawah nama
            </label>
            <button type="button" className={btnPrimary} disabled={busy || !draft}
              onClick={() => act(() => api("/admin/certificate-template/settings", { method: "PUT", body: JSON.stringify(look) }), "Pengaturan template disimpan.")}>
              Simpan pengaturan
            </button>
          </div>
        </div>
      )}
      <Notice error={message || error} />
    </section>
  );
}

/* ------------------------------------------------------------------ */
/* Persetujuan sertifikat (Admin Pusat saja)                           */
/* ------------------------------------------------------------------ */

type QueueItem = {
  id: number; code: string; display_name: string; username: string; school_name: string | null;
  module_title: string; quiz_title: string; score: number; status: CertificateStatus; issued_at: string; note: string | null;
};

export function CertificatesView({ schools, notify }: { schools: School[]; notify: (m: string) => void }) {
  const [status, setStatus] = useState<CertificateStatus | "">("PENDING");
  const [schoolId, setSchoolId] = useState("");
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [version, setVersion] = useState(0);
  const [selected, setSelected] = useState<number[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const params = new URLSearchParams({ q, limit: String(PAGE), offset: String(offset) });
  if (status) params.set("status", status);
  if (schoolId) params.set("school_id", schoolId);
  const { data, error, loading } = useApi<Page<QueueItem>>(`/admin/certificates?${params}`, version);
  const items = data?.items ?? [];
  const pending = items.filter((c) => c.status === "PENDING");

  async function act(action: () => Promise<unknown>, done: string) {
    setBusy(true);
    setMessage("");
    try {
      await action();
      notify(done);
      setSelected([]);
      setVersion((v) => v + 1);
    } catch (err) {
      setMessage(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  function approve(ids: number[]) {
    if (!ids.length) return;
    act(() => api("/admin/certificates/approve", { method: "POST", body: JSON.stringify({ ids }) }), `${ids.length} sertifikat disetujui.`);
  }

  // Setujui ulang sertifikat yang pernah ditolak (persetujuan massal hanya untuk yang menunggu).
  function reapprove(c: QueueItem) {
    if (!window.confirm(`Setujui sertifikat ${c.display_name} yang sebelumnya ditolak?`)) return;
    act(() => api(`/admin/certificates/${c.id}`, { method: "PATCH", body: JSON.stringify({ status: "APPROVED" }) }), "Sertifikat disetujui.");
  }

  function reject(c: QueueItem) {
    const revoke = c.status === "APPROVED";
    const note = window.prompt(`Alasan ${revoke ? "mencabut" : "menolak"} sertifikat ${c.display_name} (akan dilihat siswa):`, c.note ?? "");
    if (note === null) return;
    if (!note.trim()) return setMessage(`Alasan ${revoke ? "pencabutan" : "penolakan"} wajib diisi.`);
    act(() => api(`/admin/certificates/${c.id}`, { method: "PATCH", body: JSON.stringify({ status: "REJECTED", note: note.trim() }) }), revoke ? "Sertifikat dicabut." : "Sertifikat ditolak.");
  }

  const reset = (fn: () => void) => { fn(); setOffset(0); setSelected([]); };
  return (
    <div className="space-y-4">
    <CertificateTemplate notify={notify} />
    <section className={card}>
      <h2 className={title}>Persetujuan sertifikat</h2>
      <p className={muted}>Sertifikat baru bisa diunduh siswa dan diverifikasi publik setelah disetujui Admin Pusat.</p>
      <div className="mt-3 flex flex-wrap gap-2">
        <select aria-label="Status" className={`${field} md:w-44`} value={status} onChange={(e) => reset(() => setStatus(e.target.value as CertificateStatus | ""))}>
          <option value="PENDING">Menunggu</option>
          <option value="APPROVED">Disetujui</option>
          <option value="REJECTED">Ditolak</option>
          <option value="">Semua status</option>
        </select>
        <SchoolPicker schools={schools} value={schoolId} onChange={(v) => reset(() => setSchoolId(v))} />
        <input aria-label="Cari sertifikat" placeholder="Cari nama, username, kode…" className={`${field} md:w-64`} value={q} onChange={(e) => reset(() => setQ(e.target.value))} />
        {pending.length > 0 && (
          <button type="button" className={btnPrimary} disabled={busy || !selected.length} onClick={() => approve(selected)}>
            Setujui terpilih ({selected.length})
          </button>
        )}
      </div>
      {message && <p role="alert" className="mt-2 text-xs font-bold text-red-strong">{message}</p>}
      <Notice error={error} loading={loading} />
      {!loading && !error && !items.length && <p className={`mt-3 ${muted}`}>Tidak ada sertifikat.</p>}
      {pending.length > 1 && (
        <label className={`mt-3 flex items-center gap-2 ${muted}`}>
          <input type="checkbox" checked={selected.length === pending.length}
            onChange={(e) => setSelected(e.target.checked ? pending.map((c) => c.id) : [])} />
          Pilih semua yang menunggu di halaman ini
        </label>
      )}
      <ul className="mt-2 divide-y divide-edge-soft dark:divide-slate-800">
        {items.map((c) => (
          <li key={c.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5">
            <label className="flex min-w-0 items-start gap-2">
              {c.status === "PENDING" && (
                <input type="checkbox" className="mt-1" aria-label={`Pilih ${c.display_name}, ${c.module_title}`} checked={selected.includes(c.id)}
                  onChange={(e) => setSelected(e.target.checked ? [...selected, c.id] : selected.filter((id) => id !== c.id))} />
              )}
              <span className="min-w-0">
                <span className="block text-sm font-extrabold text-slate-ink dark:text-slate-200">
                  {c.display_name} <span className={`${badge} ${STATUS_STYLE[c.status]}`}>{STATUS_LABEL[c.status]}</span>
                </span>
                <span className={`block ${muted}`}>
                  @{c.username} · {c.school_name ?? "Tanpa sekolah"} · {c.module_title} · nilai {c.score} · {new Date(c.issued_at).toLocaleDateString("id-ID")}
                </span>
                {c.note && <span className={`block ${muted}`}>Catatan: {c.note}</span>}
              </span>
            </label>
            <div className="flex gap-2">
              <button type="button" className={btnSoft} disabled={busy} aria-label={`Unduh PDF sertifikat ${c.display_name}`}
                onClick={() => act(() => downloadFile(`/admin/certificates/${c.id}/pdf`, `${c.code}.pdf`), "PDF sertifikat diunduh.")}>Unduh PDF</button>
              {c.status === "PENDING" && <button type="button" className={btnPrimary} disabled={busy} onClick={() => approve([c.id])}>Setujui</button>}
              {c.status === "REJECTED" && <button type="button" className={btnPrimary} disabled={busy} onClick={() => reapprove(c)}>Setujui</button>}
              {c.status !== "REJECTED" && <button type="button" className={btnSoft} disabled={busy} onClick={() => reject(c)}>{c.status === "APPROVED" ? "Cabut" : "Tolak"}</button>}
            </div>
          </li>
        ))}
      </ul>
      {(data?.total ?? 0) > PAGE && (
        <div className="mt-3 flex items-center justify-end gap-2">
          <button type="button" className={btnSoft} disabled={offset === 0} onClick={() => reset(() => setOffset(Math.max(0, offset - PAGE)))}>Sebelumnya</button>
          <span className={muted}>{offset + 1}–{Math.min(offset + PAGE, data?.total ?? 0)} dari {data?.total}</span>
          <button type="button" className={btnSoft} disabled={offset + PAGE >= (data?.total ?? 0)} onClick={() => reset(() => setOffset(offset + PAGE))}>Berikutnya</button>
        </div>
      )}
    </section>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Laporan dan ekspor Excel                                             */
/* ------------------------------------------------------------------ */

type SchoolSummary = {
  school_id: number; school_name: string; city: string | null; active: boolean; instructors: number; students: number;
  active_students: number; mean_progress: number | null; mean_pre: number | null; mean_post: number | null;
  certificates_approved: number; certificates_pending: number; certificates_rejected: number;
};
type Summary = {
  totals: { schools: number; students: number; certificates_approved: number; certificates_pending: number; certificates_rejected: number };
  schools: SchoolSummary[];
};

export function ReportsView({ role, schools }: { role: StaffRole; schools: School[] }) {
  const central = role === "ADMIN" || schools.length > 1;
  const [schoolId, setSchoolId] = useState("");
  const query = central && schoolId ? `?school_id=${schoolId}` : "";
  const { data, error, loading } = useApi<Summary>(`/reports/summary${query}`);
  const [downloading, setDownloading] = useState(false);
  const [message, setMessage] = useState("");

  async function exportExcel() {
    setDownloading(true);
    setMessage("");
    try {
      await downloadFile(`/reports/export.xlsx${query}`, `laporan-simula-${today()}.xlsx`);
    } catch (err) {
      setMessage(errorMessage(err));
    } finally {
      setDownloading(false);
    }
  }

  const t = data?.totals;
  const tiles = t ? [
    ...(central ? [{ label: "Sekolah", value: t.schools }] : []),
    { label: "Siswa", value: t.students },
    { label: "Sertifikat disetujui", value: t.certificates_approved },
    { label: "Menunggu persetujuan", value: t.certificates_pending },
    { label: "Ditolak", value: t.certificates_rejected },
  ] : [];
  const num = (v: number | null) => (v === null ? "–" : v);
  return (
    <div className="space-y-4">
      <section className={card}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className={title}>Laporan</h2>
            <p className={muted}>Ringkasan sekolah, siswa, dan sertifikat. File Excel berisi 3 sheet: Ringkasan Sekolah, Siswa, Sertifikat.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {central && <SchoolPicker schools={schools} value={schoolId} onChange={setSchoolId} />}
            <button type="button" className={btnPrimary} disabled={downloading} onClick={exportExcel}>
              {downloading ? "Menyiapkan…" : "Unduh Excel"}
            </button>
          </div>
        </div>
        {message && <p role="alert" className="mt-2 text-xs font-bold text-red-strong">{message}</p>}
        <Notice error={error} loading={loading} />
        {tiles.length > 0 && (
          <div className="mt-3 grid grid-cols-2 gap-3 md:grid-cols-5">
            {tiles.map((tile) => (
              <div key={tile.label} className="rounded-[14px] border-[1.5px] border-edge dark:border-slate-700 p-3">
                <span className="block text-2xl font-black tabular-nums text-navy dark:text-white">{tile.value}</span>
                <span className={muted}>{tile.label}</span>
              </div>
            ))}
          </div>
        )}
      </section>
      {!!data?.schools.length && (
        <section className={`${card} overflow-x-auto`}>
          <table className="w-full min-w-[720px] text-left text-xs">
            <thead className="text-slate-muted">
              <tr>
                {["Sekolah", "Pembina", "Siswa", "Aktif", "Progres", "PRE", "POST", "Disetujui", "Menunggu", "Ditolak"].map((h) => (
                  <th key={h} className="py-2 pr-3 font-extrabold">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-edge-soft dark:divide-slate-800 font-semibold text-slate-ink dark:text-slate-200">
              {data.schools.map((s) => (
                <tr key={s.school_id}>
                  <td className="py-2 pr-3 font-extrabold">{s.school_name}{s.active ? "" : " (dikunci)"}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.instructors}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.students}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.active_students}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.mean_progress === null ? "–" : `${s.mean_progress}%`}</td>
                  <td className="py-2 pr-3 tabular-nums">{num(s.mean_pre)}</td>
                  <td className="py-2 pr-3 tabular-nums">{num(s.mean_post)}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.certificates_approved}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.certificates_pending}</td>
                  <td className="py-2 pr-3 tabular-nums">{s.certificates_rejected}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}
