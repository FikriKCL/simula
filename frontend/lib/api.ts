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
    throw new ApiError(
      "Backend tidak dapat dihubungi. Pastikan server API berjalan.",
      0,
    );
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    if (response.status === 401 && token) {
      sessionStorage.removeItem("simula-token");
      window.dispatchEvent(new Event("simula-auth-expired"));
    }
    throw new ApiError(
      typeof data.detail === "string"
        ? data.detail
        : fieldMessage(data.detail) ||
            "Permintaan gagal. Periksa isian dan coba lagi.",
      response.status,
    );
  }
  return response;
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await request(path, init);
  if (response.status === 204) return undefined as T;
  return response.json();
}
export function logout() {
  sessionStorage.removeItem("simula-token");
  window.location.replace("/login");
}
export async function downloadCertificate(id: number, code: string) {
  const response = await request(`/certificates/${id}/download`);
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = `${code}.pdf`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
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
  feedback: { question_id: number; correct: boolean; explanation: string }[];
};
