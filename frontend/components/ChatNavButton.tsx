"use client";

import { PikoAvatar } from "./PikoAvatar";

/** Menu bawah HP: membuka chat Dokter Piko (tombol melayang disembunyikan di HP agar tidak menutupi isi). */
export default function ChatNavButton() {
  return (
    <button
      type="button"
      onClick={() => window.dispatchEvent(new Event("simula-open-chat"))}
      aria-label="Tanya Dokter Piko"
      className="hidden flex-1 items-center justify-center rounded-[14px] border-2 border-transparent px-2 py-2 max-[720px]:flex"
    >
      <PikoAvatar size={34} className="ring-2 ring-brand" />
    </button>
  );
}
