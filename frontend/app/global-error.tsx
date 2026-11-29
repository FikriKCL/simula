"use client"; // Error boundary harus Client Component

import { useEffect } from "react";

/** Cadangan bila layout utama ikut gagal. Tanpa CSS global, jadi gaya ditulis langsung. */
export default function GlobalError({ error, retry }: { error: unknown; retry: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <html lang="id">
      <body style={{ margin: 0, minHeight: "100vh", display: "grid", placeItems: "center", fontFamily: "system-ui, sans-serif", padding: 24 }}>
        <title>SIMULA</title>
        <div role="alert" style={{ maxWidth: 420, textAlign: "center" }}>
          <h1 style={{ fontSize: 24, margin: "0 0 12px" }}>Halaman gagal dimuat</h1>
          <p style={{ margin: "0 0 20px", opacity: 0.75 }}>Terjadi kesalahan. Coba muat ulang halaman ini.</p>
          <button
            type="button"
            onClick={() => retry()}
            style={{ cursor: "pointer", border: 0, borderRadius: 14, padding: "12px 24px", background: "#e5252a", color: "#fff", fontWeight: 800 }}
          >
            Coba lagi
          </button>
        </div>
      </body>
    </html>
  );
}
