import AuthGate from "@/components/AuthGate";
import InlineScript from "@/components/InlineScript";
import { THEME_INIT_SCRIPT } from "@/lib/theme-script";
import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import "./globals.css";

// Font variabel subset latin disimpan lokal: next/font/google gagal di `next dev` (Turbopack) untuk Baloo 2.
const body = localFont({
  src: "./fonts/nunito-latin.woff2",
  weight: "400 900",
  variable: "--font-body",
  display: "swap",
});

const display = localFont({
  src: "./fonts/baloo-2-latin.woff2",
  weight: "600 800",
  variable: "--font-display",
  display: "swap",
});

export const metadata: Metadata = {
  title: { default: "SIMULA - Pembelajaran PMR", template: "%s | SIMULA" },
  description: "Belajar pertolongan pertama dengan cara yang menyenangkan",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  // Shrink the layout (not overlay it) when the mobile keyboard opens, so the input stays visible
  interactiveWidget: "resizes-content",
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#020618" },
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="id"
      data-theme="light"
      className={`${body.variable} ${display.variable}`}
      suppressHydrationWarning
    >
      <head>
        <InlineScript html={THEME_INIT_SCRIPT} />
      </head>
      <body>
        <AuthGate>{children}</AuthGate>
      </body>
    </html>
  );
}
