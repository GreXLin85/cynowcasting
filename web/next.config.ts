import type { NextConfig } from "next";

// API (FastAPI, engine/) — tarayıcı yalnızca /api/* görür.
const API = process.env.CYNOWCAST_API ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API}/:path*` }];
  },
};

export default nextConfig;
