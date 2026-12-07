import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Repo punya package-lock.json di root dan di frontend; tetapkan root agar Next tidak menebak.
  turbopack: { root: __dirname },
};

export default nextConfig;
