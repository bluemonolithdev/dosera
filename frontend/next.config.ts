import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  // Allow backend API images
  images: {
    remotePatterns: [
      { protocol: "http", hostname: "localhost" },
      { protocol: "https", hostname: "dosera.com" },
      { protocol: "https", hostname: "*.amazonaws.com" },
    ],
  },
};

export default nextConfig;
