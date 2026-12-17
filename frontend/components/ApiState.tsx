"use client";
import { useEffect, useState } from "react";
import { api, ApiError, errorMessage } from "@/lib/api";
export function useApiData<T>(path: string) {
  const [version, setVersion] = useState(0);
  const key = `${version}:${path}`;
  const [result, setResult] = useState<{
    key: string;
    path: string;
    data: T | null;
    error: string;
    retryable?: boolean;
  } | null>(null);
  useEffect(() => {
    let active = true;
    api<T>(path)
      .then((data) => {
        if (active) setResult({ key, path, data, error: "" });
      })
      .catch((e) => {
        // 4xx (selain 408/429) tidak akan berubah bila diulang, jadi tombol "Coba lagi" disembunyikan
        const retryable = !(e instanceof ApiError) || e.status >= 500 || e.status === 408 || e.status === 429;
        if (active) setResult({ key, path, data: null, error: errorMessage(e), retryable });
      });
    return () => {
      active = false;
    };
  }, [path, key]);
  const current = result?.key === key ? result : null;
  // reload() keeps showing the previous data of the same path, so components don't remount (and lose state)
  const shown = current ?? (result?.path === path && result.data ? result : null);
  const reload = () => setVersion((v) => v + 1);
  return {
    data: shown?.data || null,
    error: current?.error || "",
    loading: !shown,
    reload,
    /** Untuk tombol "Coba lagi": undefined bila error tidak bisa diperbaiki dengan mengulang. */
    retry: current?.retryable ? reload : undefined,
  };
}
export default function ApiState({
  loading,
  error,
  retry,
}: {
  loading: boolean;
  error: string;
  retry?: () => void;
}) {
  if (loading)
    return (
      <p role="status" className="p-6 text-muted">
        Memuat data…
      </p>
    );
  if (error)
    return (
      <div role="alert" className="p-6 text-brand">
        {error}{" "}
        {retry && (
          <button className="underline" onClick={retry}>
            Coba lagi
          </button>
        )}
      </div>
    );
  return null;
}
