export const API_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"
).replace(/\/$/, "");
const API_ORIGIN = new URL(API_URL).origin;
/** Alamat lengkap aset dari API: path relatif (/uploads/...) atau URL lama localhost:8000 ikut host API saat ini. */
export function assetUrl(url?: string | null) {
  if (!url) return undefined;
  if (url.startsWith("/")) return API_ORIGIN + url;
  return url.replace(/^https?:\/\/(localhost|127\.0\.0\.1):8000(?=\/(uploads|static)\/)/, API_ORIGIN);
}
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}
// Pesan validasi (422) per kolom, supaya pengguna tahu isian mana yang salah.
const FIELD_ERRORS: Record<string, string> = {
  email: "Alamat email tidak valid.",
  password: "Password minimal 10 karakter.",
  display_name: "Nama minimal 2 karakter.",
  username: "Username hanya boleh huruf kecil, angka, dan garis bawah.",
};
// Pesan umum per status, dipakai bila server tidak memberi pesan yang layak dibaca pengguna
const NETWORK_MESSAGE = "Tidak dapat terhubung ke server. Periksa koneksi internet, lalu coba lagi.";
const SERVER_MESSAGE = "Terjadi gangguan pada server. Coba lagi beberapa saat lagi.";
export const GENERIC_MESSAGE = "Terjadi kesalahan. Coba lagi.";
const STATUS_MESSAGES: Record<number, string> = {
  400: "Permintaan tidak dapat diproses. Periksa isian dan coba lagi.",
  401: "Sesi berakhir. Silakan masuk lagi.",
  403: "Kamu tidak memiliki akses untuk tindakan ini.",
  404: "Data tidak ditemukan.",
  405: GENERIC_MESSAGE,
  409: "Data sudah berubah. Muat ulang halaman, lalu coba lagi.",
  413: "Ukuran file terlalu besar.",
  422: "Permintaan gagal. Periksa isian dan coba lagi.",
  429: "Terlalu banyak permintaan. Tunggu sebentar, lalu coba lagi.",
};
// Pesan bawaan framework (bahasa Inggris/teknis) tidak ditampilkan apa adanya
const TECHNICAL_DETAIL = /^(not found|not authenticated|method not allowed|internal server error|bad request|forbidden|unauthorized)$|token|traceback|exception|sql|errno/i;
function statusMessage(status: number) {
  return status >= 500 ? SERVER_MESSAGE : STATUS_MESSAGES[status] || GENERIC_MESSAGE;
}
/**
 * Pesan error yang aman ditampilkan ke pengguna.
 * ApiError dan Error buatan aplikasi sudah berisi kalimat untuk pengguna;
 * error runtime (TypeError, SyntaxError, dll.) diganti pesan umum dan dicatat di console untuk developer.
 */
export function errorMessage(error: unknown, fallback = GENERIC_MESSAGE) {
  if (error instanceof ApiError) return error.message;
  if (error instanceof Error && error.name === "Error" && error.message) return error.message;
  console.error(error);
  return fallback;
}
function fieldMessage(detail: unknown) {
  if (!Array.isArray(detail)) return null;
  for (const item of detail) {
    const field = Array.isArray(item?.loc) ? item.loc[item.loc.length - 1] : null;
    if (typeof field === "string" && FIELD_ERRORS[field]) return FIELD_ERRORS[field];
  }
  return null;
}
// Sesi berjalan: token diperbarui saat sisa umurnya < 10 menit, jadi pengguna aktif tidak terlempar keluar.
let refreshing: Promise<void> | null = null;
function tokenExpiry(token: string) {
  try {
    const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    return Number(payload.exp) * 1000 || 0;
  } catch {
    return 0;
  }
}
export function refreshSession() {
  if (typeof window === "undefined" || refreshing) return refreshing;
  const token = sessionStorage.getItem("simula-token");
  if (!token) return null;
  const left = tokenExpiry(token) - Date.now();
  if (left <= 0 || left > 10 * 60_000) return null;
  refreshing = fetch(`${API_URL}/auth/refresh`, { method: "POST", headers: { Authorization: `Bearer ${token}` } })
    .then((r) => (r.ok ? r.json() : null))
    .then((d) => {
      if (d?.access_token && sessionStorage.getItem("simula-token") === token)
        sessionStorage.setItem("simula-token", d.access_token);
    })
    .catch(() => {})
    .finally(() => {
      refreshing = null;
    });
  return refreshing;
}
async function request(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  await refreshSession();
  const token =
    typeof window === "undefined"
      ? null
      : sessionStorage.getItem("simula-token");
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData))
    headers.set("Content-Type", "application/json");
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(NETWORK_MESSAGE, 0);
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    if (response.status === 401 && token) {
      sessionStorage.removeItem("simula-token");
      window.dispatchEvent(new Event("simula-auth-expired"));
    }
    const detail = typeof data.detail === "string" ? data.detail.trim() : "";
    let message: string;
    if (response.status >= 500) message = SERVER_MESSAGE;
    else if (detail && !TECHNICAL_DETAIL.test(detail)) message = detail;
    else message = fieldMessage(data.detail) || statusMessage(response.status);
    if (response.status >= 500 || (detail && message !== detail))
      console.error(`API ${response.status} ${path}`, data);
    throw new ApiError(message, response.status);
  }
  return response;
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await request(path, init);
  if (response.status === 204) return undefined as T;
  try {
    return (await response.json()) as T;
  } catch (error) {
    console.error(`API ${path}: respons bukan JSON`, error);
    throw new ApiError(SERVER_MESSAGE, response.status);
  }
}
/** Halaman masuk sesuai area: admin/pembina punya halaman masuk sendiri. */
export const loginPath = (pathname: string) => (/^\/admin(\/|$)/.test(pathname) ? "/admin/login" : "/login");
export function logout() {
  sessionStorage.removeItem("simula-token");
  window.location.replace(loginPath(window.location.pathname));
}
/** Unduh file dari API (dengan token login) dan simpan dengan nama `filename`. */
function saveBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename.replace(/[\\/:*?"<>|]+/g, " ").trim();
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
export async function downloadFile(path: string, filename: string) {
  const response = await request(path);
  saveBlob(await response.blob(), filename);
}
/** Unduh berkas publik (/uploads) dengan nama yang rapi; atribut download diabaikan browser untuk asal berbeda. */
export async function downloadAsset(url: string, filename: string) {
  const response = await fetch(assetUrl(url) || url);
  if (!response.ok) throw new Error(`Gagal mengunduh (${response.status})`);
  saveBlob(await response.blob(), filename);
}
export function downloadCertificate(id: number, code: string) {
  return downloadFile(`/certificates/${id}/download`, `${code}.pdf`);
}
/** Peran staf: Admin Pusat (ADMIN) dan Admin Cabang/pembina sekolah (INSTRUCTOR). */
export type StaffRole = "ADMIN" | "INSTRUCTOR";
export const isStaff = (role?: string | null): role is StaffRole => role === "ADMIN" || role === "INSTRUCTOR";
export type CertificateStatus = "PENDING" | "APPROVED" | "REJECTED";
export type School = { id: number; name: string; city: string | null; address?: string | null; active?: boolean };
export type Kind = "ARTICLE" | "VIDEO" | "COMIC" | "PDF";
export type MaterialCard = {
  meta?: string;
  id: number;
  lesson_id: number;
  module_id: number;
  title: string;
  kind: Kind;
  thumbnail_key: string | null;
  cover_url?: string | null;
  required?: boolean;
  locked: boolean;
  completed: boolean;
  page_count: number | null;
  duration_seconds: number | null;
};
export type Material = MaterialCard & {
  body: string;
  url: string | null;
  video_provider: "youtube" | "vimeo" | null;
  video_id: string | null;
  pages: { image_url: string; alt: string; text: string }[];
};
export type PathTopic = {
  id: number;
  name: string;
  levels: {
    id: number;
    title: string;
    level: number;
    status: "COMPLETED" | "AVAILABLE" | "LOCKED";
  }[];
};
export type Profile = {
  user: {
    display_name: string;
    username: string;
    created_at: string;
    avatar_url: string | null;
    locale: "id" | "en";
    theme: "light" | "dark" | "system";
    xp: number;
  };
  completed_levels: number;
  total_levels: number;
  current_level: number | null;
  earned_badges: number;
  opened_materials: number;
  badges: { id: number; name: string; earned: boolean }[];
  material_progress: {
    kind: Kind;
    total: number;
    opened: number;
    completed: number;
  }[];
};
export type ModuleDetail = {
  id: number;
  title: string;
  description: string;
  lessons: { id: number; title: string; body: string }[];
  quizzes: { id: number; title: string; kind: string }[];
  /** Level sebelumnya belum selesai: materi boleh dibaca, kuis belum. */
  quiz_locked?: boolean;
};
export type QuizRun = {
  id: number;
  quiz_id: number;
  expires_at: string;
  pass_score: number;
  questions: { id: number; prompt: string; options: string[]; image_url?:string|null; option_images?: (string|null)[] }[];
};
export type QuizResult = {
  score: number;
  passed: boolean;
  xp_awarded: number;
  certificate_id: number | null;
  certificate_status?: CertificateStatus | null;
  feedback: { question_id: number; correct: boolean; explanation: string }[];
};
