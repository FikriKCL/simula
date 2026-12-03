"use client";
import { useState, type FormEvent } from "react";
import { KIND_LABEL } from "@/lib/kinds";
import { api, downloadCertificate, type CertificateStatus, type Profile, errorMessage } from "@/lib/api";
import ApiState, { useApiData } from "@/components/ApiState";
import { ProfilSkeleton } from "@/components/Loading";
import Sidebar from "@/components/Sidebar";
import RightPanel from "@/components/RightPanel";
import { PikoMascot } from "@/components/PikoMascot";
import { Cross, LockIcon } from "@/components/Icons";
import { ComicIcon, PdfIcon, VideoIcon } from "@/components/MateriIcons";
import {
  BadgeIcon,
  BookCrossIcon,
  StarIcon,
  type BadgeKind,
} from "@/components/ProfilIcons";

const panel = "rounded-[22px] border-2 border-line bg-surface shadow-pop";

export default function ProfilPage() {
  const source = useApiData<Profile>("/users/me/summary");
  const certificates =
    useApiData<
      { id: number; code: string; module_title: string; score: number; status: CertificateStatus; note: string | null }[]
    >("/certificates");
  const history = useApiData<
    { id: number; score: number; passed: boolean; created_at: string; quiz_title?: string; quiz_kind?: string; module_title?: string }[]
  >("/learning/attempts?limit=10");
  const [downloadBusy, setDownloadBusy] = useState<number | null>(null);
  const [downloadError, setDownloadError] = useState("");
  async function download(id: number, code: string) {
    setDownloadBusy(id);
    setDownloadError("");
    try {
      await downloadCertificate(id, code);
    } catch (e) {
      setDownloadError(errorMessage(e));
    } finally {
      setDownloadBusy(null);
    }
  }
  const [editing, setEditing] = useState(false);
  const [pwOpen, setPwOpen] = useState(false);
  const [pw, setPw] = useState({ current: "", next: "", repeat: "" });
  const [pwMsg, setPwMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [pwBusy, setPwBusy] = useState(false);
  async function changePassword(e: FormEvent) {
    e.preventDefault();
    if (pw.next.length < 10) return setPwMsg({ ok: false, text: "Password baru minimal 10 karakter." });
    if (pw.next !== pw.repeat) return setPwMsg({ ok: false, text: "Ulangi password baru belum sama." });
    setPwBusy(true);
    setPwMsg(null);
    try {
      await api("/users/me/password", {
        method: "POST",
        body: JSON.stringify({ current_password: pw.current, new_password: pw.next }),
      });
      setPw({ current: "", next: "", repeat: "" });
      setPwMsg({ ok: true, text: "Password berhasil diganti." });
    } catch (err) {
      setPwMsg({ ok: false, text: errorMessage(err) });
    } finally {
      setPwBusy(false);
    }
  }
  const [name, setName] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const data = source.data;
  const user = {
    name: data?.user.display_name || "",
    joined: data
      ? new Date(data.user.created_at).toLocaleDateString("id-ID", {
        month: "long",
        year: "numeric",
      })
      : "",
    rank: `${data?.user.xp || 0} XP, ${data?.earned_badges || 0} lencana`,
  };
  const stats = [
    {
      value: data?.completed_levels || 0,
      label: "Level selesai",
      icon: <Cross size={38} />,
      soft: false,
    },
    {
      value: data?.total_levels || 0,
      label: "Total level",
      icon: <BookCrossIcon size={34} />,
      soft: true,
    },
    {
      value: data?.opened_materials || 0,
      label: "Materi dibuka",
      icon: <PdfIcon size={40} />,
      soft: false,
    },
  ];
  const kinds: BadgeKind[] = [
    "plester",
    "termometer",
    "hati",
    "salib",
    "perban",
    "kotak",
    "tangan",
    "apel",
  ];
  const lencana = (data?.badges || []).map((b, i) => ({
    kind: kinds[i % kinds.length],
    label: b.name,
    earned: b.earned,
  }));
  const progres = (data?.material_progress || []).map((p) => ({
    label:
      p.kind === "ARTICLE"
        ? "Artikel"
        : p.kind === "COMIC"
          ? "Komik"
          : p.kind === "VIDEO"
            ? "Video"
            : KIND_LABEL.PDF,
    done: p.completed,
    total: p.total,
    icon:
      p.kind === "VIDEO" ? (
        <VideoIcon size={26} />
      ) : p.kind === "COMIC" ? (
        <ComicIcon size={26} />
      ) : (
        <PdfIcon size={26} />
      ),
  }));
  async function save(e: FormEvent) {
    e.preventDefault();
    if (!data) return;
    setSaving(true);
    setSaveError("");
    try {
      await api("/users/me", {
        method: "PATCH",
        body: JSON.stringify({
          display_name: name,
          avatar_url: data.user.avatar_url,
          locale: data.user.locale,
          theme: data.user.theme,
        }),
      });
      setEditing(false);
      source.reload();
    } catch (e) {
      setSaveError(errorMessage(e));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="grid min-h-screen grid-cols-[240px_minmax(0,1fr)_320px] max-[1100px]:grid-cols-[200px_minmax(0,1fr)] max-[720px]:grid-cols-1">
      <Sidebar active="profil" />

      <main className="relative overflow-hidden pb-30 pt-6">
        <div className="mx-auto flex w-[min(800px,calc(100%-48px))] flex-col gap-4">
          {/* Banner */}
          <div className="flex items-center justify-between rounded-[20px] bg-sky px-[26px] py-[18px] text-navy-2 shadow-[0_5px_0_var(--blue-edge)] dark:text-white">
            <div>
              <h1 className="font-heading text-[22px] font-extrabold">
                Profil Saya
              </h1>
              <p className="mt-0.5 text-[13px] font-bold">
                Lihat semua perjalanan belajarmu
              </p>
            </div>
            <button
              disabled={!data}
              onClick={() => {
                setName(data?.user.display_name || "");
                setEditing(true);
              }}
              className="cursor-pointer rounded-[14px] border-[3px] border-navy-2 bg-white px-6 py-2.5 font-heading text-sm font-extrabold text-navy-2 shadow-[0_3px_0_var(--navy-2)] transition active:translate-y-[3px] active:shadow-none disabled:cursor-not-allowed disabled:opacity-60"
            >
              Ubah Profil
            </button>
          </div>

          {/* Error (kosong kalau tidak ada error). Loading ditangani kerangka di bawah. */}
          <ApiState loading={false} error={source.error} retry={source.reload} />

          {data ? (
            <>
              {editing && (
                <form onSubmit={save} className={`${panel} grid gap-3.5 p-5`}>
                  <label className="grid gap-1.5 font-heading text-sm font-extrabold">
                    Nama tampilan
                    <input
                      minLength={2}
                      maxLength={100}
                      required
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      className="rounded-[14px] border-2 border-line bg-page px-3.5 py-2.5 text-[15px] font-semibold text-ink outline-none transition focus:border-sky-dark focus:ring-4 focus:ring-sky-soft"
                    />
                  </label>

                  {saveError && (
                    <p
                      role="alert"
                      className="rounded-[14px] bg-brand-soft px-3.5 py-2.5 text-sm font-bold text-brand"
                    >
                      {saveError}
                    </p>
                  )}

                  <div className="flex gap-2.5">
                    <button
                      type="submit"
                      disabled={saving}
                      className="flex-1 cursor-pointer rounded-[14px] bg-brand px-5 py-2.5 font-heading text-sm font-extrabold text-white shadow-[0_4px_0_var(--red-shadow)] transition active:translate-y-1 active:shadow-none disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      {saving ? "Menyimpan…" : "Simpan"}
                    </button>
                    <button
                      type="button"
                      onClick={() => setEditing(false)}
                      className="cursor-pointer rounded-[14px] border-2 border-line bg-surface px-5 py-2.5 font-heading text-sm font-extrabold text-muted shadow-[0_4px_0_var(--border)] transition hover:bg-sky-soft active:translate-y-1 active:shadow-none"
                    >
                      Batal
                    </button>
                  </div>
                </form>
              )}

              {/* Kartu profil */}
              <section
                className={`${panel} flex items-center gap-[26px] py-6 pl-7 pr-6 max-[560px]:flex-col max-[560px]:text-center`}
              >
                <div className="relative m-2 size-[118px] shrink-0 overflow-hidden rounded-full bg-sky-soft shadow-[0_0_0_7px_var(--red-soft)]">
                  {/* Potong maskot supaya hanya kepala yang tampak */}
                  <PikoMascot className="absolute -left-9 -top-3.5 h-auto w-[190px]" />
                </div>
                <div>
                  <h2 className="font-heading text-4xl font-extrabold leading-[1.1]">
                    {user.name}
                  </h2>
                  <p className="mt-1 text-[17px] font-semibold text-muted">
                    Bergabung sejak {user.joined}
                  </p>
                  <span className="mt-3 inline-flex items-center gap-2 rounded-full bg-brand-soft px-4 py-1.5 font-heading text-sm font-extrabold text-brand">
                    <StarIcon size={16} />
                    {user.rank}
                  </span>
                </div>
              </section>

              {/* Statistik */}
              <div className="grid grid-cols-3 gap-3.5 max-[900px]:grid-cols-1">
                {stats.map((s) => (
                  <div
                    key={s.label}
                    className={`${panel} flex items-center gap-3.5 rounded-[18px] px-[18px] py-4`}
                  >
                    <div
                      className={`grid size-[42px] shrink-0 place-items-center ${s.soft ? "rounded-full bg-sky-soft" : ""
                        }`}
                    >
                      {s.icon}
                    </div>
                    <div>
                      <strong className="block font-heading text-2xl font-extrabold leading-[1.1]">
                        {s.value}
                      </strong>
                      <span className="text-sm font-semibold text-muted">
                        {s.label}
                      </span>
                    </div>
                  </div>
                ))}
              </div>

              {/* Sertifikat */}
              <section className={`${panel} p-5`}>
                <h3 className="mb-3.5 font-heading text-xl font-extrabold">
                  Sertifikat Saya
                </h3>
                <ApiState
                  loading={certificates.loading}
                  error={certificates.error}
                  retry={certificates.reload}
                />
                {certificates.data?.length === 0 && (
                  <p className="rounded-[14px] bg-sky-soft px-4 py-3 text-sm font-semibold text-muted">
                    Belum ada sertifikat. Lulus tes akhir sebuah level untuk
                    mendapatkannya.
                  </p>
                )}
                <ul className="flex flex-col gap-2.5">
                  {certificates.data?.map((c) => (
                    <li
                      key={c.id}
                      className="flex items-center justify-between gap-3 rounded-[14px] border-2 border-line px-4 py-3"
                    >
                      <div className="min-w-0">
                        <p className="truncate font-heading text-[15px] font-extrabold">
                          {c.module_title}
                        </p>
                        <p className="text-xs font-bold text-muted">
                          Nilai {c.score}, kode {c.code}
                        </p>
                        {c.status === "PENDING" && (
                          <p className="text-xs font-bold text-sky-dark">Menunggu persetujuan Admin Pusat</p>
                        )}
                        {c.status === "REJECTED" && (
                          <p className="text-xs font-bold text-brand">
                            Tidak disetujui{c.note ? `: ${c.note}` : ""}. Kerjakan lagi tes akhirnya untuk mengajukan ulang.
                          </p>
                        )}
                      </div>
                      {c.status === "APPROVED" && <button
                        disabled={downloadBusy !== null}
                        onClick={() => download(c.id, c.code)}
                        className="shrink-0 cursor-pointer rounded-[12px] border-2 border-brand px-4 py-2 font-heading text-xs font-extrabold text-brand transition hover:bg-brand-soft disabled:cursor-wait disabled:opacity-60"
                      >
                        {downloadBusy === c.id ? "Mengunduh…" : "Unduh PDF"}
                      </button>}
                    </li>
                  ))}
                </ul>
                {downloadError && (
                  <p role="alert" className="mt-2 text-sm font-bold text-brand">
                    {downloadError}
                  </p>
                )}
              </section>

              {/* Keamanan akun: ganti password (mis. setelah admin memberi password sementara) */}
              <section className={`${panel} p-5`}>
                <div className="flex items-center justify-between gap-3">
                  <h3 className="font-heading text-xl font-extrabold">Keamanan Akun</h3>
                  <button
                    type="button"
                    onClick={() => {
                      setPwOpen((v) => !v);
                      setPwMsg(null);
                    }}
                    className="cursor-pointer rounded-[12px] border-2 border-line px-4 py-2 font-heading text-xs font-extrabold text-muted hover:bg-sky-soft"
                  >
                    {pwOpen ? "Tutup" : "Ubah password"}
                  </button>
                </div>
                {pwOpen && (
                  <form onSubmit={changePassword} className="mt-4 grid gap-3 sm:grid-cols-3">
                    {([
                      ["current", "Password lama", "current-password"],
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
                    <div className="flex items-center gap-3 sm:col-span-3">
                      <button
                        disabled={pwBusy}
                        className="cursor-pointer rounded-[12px] bg-brand px-5 py-2.5 font-heading text-sm font-extrabold text-white shadow-[0_3px_0_var(--red-shadow)] disabled:opacity-60"
                      >
                        {pwBusy ? "Menyimpan…" : "Simpan password"}
                      </button>
                      {pwMsg && (
                        <p role={pwMsg.ok ? "status" : "alert"} className={`text-sm font-bold ${pwMsg.ok ? "text-sky-dark" : "text-brand"}`}>
                          {pwMsg.text}
                        </p>
                      )}
                    </div>
                  </form>
                )}
              </section>

              {/* Riwayat kuis: 10 percobaan terakhir */}
              <section className={`${panel} p-5`}>
                <h3 className="mb-3.5 font-heading text-xl font-extrabold">Riwayat Kuis</h3>
                <ApiState loading={history.loading} error={history.error} retry={history.reload} />
                {history.data?.length === 0 && (
                  <p className="rounded-[14px] bg-sky-soft px-4 py-3 text-sm font-semibold text-muted">
                    Belum ada kuis yang dikerjakan.
                  </p>
                )}
                <ul className="flex flex-col gap-2">
                  {history.data?.map((a) => (
                    <li key={a.id} className="flex items-center justify-between gap-3 rounded-[14px] border-2 border-line px-4 py-2.5">
                      <div className="min-w-0">
                        <p className="truncate font-heading text-[15px] font-extrabold">
                          {a.quiz_kind === "POST" ? "Tes akhir" : "Tes awal"}: {a.module_title || a.quiz_title}
                        </p>
                        <p className="text-xs font-bold text-muted">
                          {new Date(a.created_at).toLocaleString("id-ID", { dateStyle: "medium", timeStyle: "short" })}
                        </p>
                      </div>
                      <span
                        className={`shrink-0 rounded-full px-3 py-1 font-heading text-sm font-extrabold tabular-nums ${
                          a.passed ? "bg-sky-soft text-sky-dark" : "bg-brand-soft text-brand"
                        }`}
                      >
                        {a.score} {a.passed ? "lulus" : "belum lulus"}
                      </span>
                    </li>
                  ))}
                </ul>
              </section>

              {/* Lencana + Progres */}
              <div className="grid grid-cols-2 items-stretch gap-3.5 max-[900px]:grid-cols-1">
                <section className={`${panel} p-5`}>
                  <h3 className="mb-3.5 font-heading text-xl font-extrabold">
                    Lencana Saya
                  </h3>
                  <div className="grid grid-cols-4 gap-x-1.5 gap-y-3">
                    {lencana.map((b) => (
                      <div
                        key={b.label}
                        className={`flex flex-col items-center gap-1.5 text-center text-xs font-extrabold leading-tight ${b.earned ? "" : "text-muted"
                          }`}
                      >
                        <div
                          className={`relative mb-1 grid size-[58px] place-items-center rounded-full ${b.earned
                              ? "bg-gold-soft shadow-[0_4px_0_var(--gold)]"
                              : "bg-lock shadow-[0_4px_0_var(--lock-edge)] [&_svg]:opacity-55 [&_svg]:grayscale"
                            }`}
                        >
                          <BadgeIcon kind={b.kind} size={32} />
                          {/* Terkunci jelas terlihat: gembok, bukan hanya warna pudar */}
                          {!b.earned && (
                            <span className="absolute -bottom-1 -right-1 grid size-6 place-items-center rounded-full border-2 border-surface bg-muted text-white">
                              <LockIcon size={11} />
                            </span>
                          )}
                        </div>
                        <span>{b.label}</span>
                        <span className="sr-only">{b.earned ? "(sudah didapat)" : "(belum didapat)"}</span>
                      </div>
                    ))}
                  </div>
                </section>

                <section className={`${panel} p-5`}>
                  <h3 className="mb-3.5 font-heading text-xl font-extrabold">
                    Progres Materi
                  </h3>
                  <div className="flex flex-col gap-[18px]">
                    {progres.map((p) => (
                      <div key={p.label}>
                        <div className="mb-2 flex items-center justify-between">
                          <span className="flex items-center gap-2.5 font-heading text-[17px] font-extrabold">
                            {p.icon}
                            {p.label}
                          </span>
                          <span className="text-[13px] font-bold text-muted">
                            {p.done} dari {p.total}
                          </span>
                        </div>
                        <div
                          className="h-3 overflow-hidden rounded-full bg-line"
                          role="progressbar"
                          aria-label={p.label}
                          aria-valuemin={0}
                          aria-valuemax={p.total}
                          aria-valuenow={p.done}
                        >
                          <div
                            className="h-full w-full origin-left rounded-full bg-sky-dark transition-transform duration-500"
                            style={{
                              transform: `scaleX(${p.total ? p.done / p.total : 0})`,
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
                <span></span>
                <span></span>
              </div>
            </>
          ) : !source.error ? (
            <ProfilSkeleton />
          ) : null}
        </div>
      </main>

      <RightPanel />
    </div>
  );
}