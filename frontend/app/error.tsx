"use client"; // Error boundary harus Client Component

import { useEffect } from "react";
import Link from "next/link";

/** Halaman gagal tampil: pesan ramah untuk pengguna, detail error hanya di console developer. */
export default function ErrorPage({ error, retry }: { error: unknown; retry: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <main className="grid min-h-screen place-items-center bg-page px-6">
      <div role="alert" className="w-full max-w-md rounded-[22px] border-2 border-line bg-surface p-8 text-center shadow-pop">
        <h1 className="font-heading text-2xl font-extrabold text-ink">Halaman gagal dimuat</h1>
        <p className="my-3 font-semibold text-muted">Terjadi kesalahan. Coba muat ulang halaman ini.</p>
        <div className="mt-5 flex flex-wrap justify-center gap-3">
          <button
            type="button"
            onClick={() => retry()}
            className="cursor-pointer rounded-[14px] bg-brand px-6 py-3 font-heading text-sm font-extrabold text-white"
          >
            Coba lagi
          </button>
          <Link href="/login" className="rounded-[14px] border-2 border-line px-6 py-3 font-heading text-sm font-extrabold text-ink no-underline">
            Ke beranda
          </Link>
        </div>
      </div>
    </main>
  );
}
