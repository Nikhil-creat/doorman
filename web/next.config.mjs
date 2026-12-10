const API = process.env.API_URL || "http://127.0.0.1:8000";
export default { poweredByHeader: false, productionBrowserSourceMaps: false, async rewrites() { return [{ source: "/api/:path*", destination: API + "/:path*" }]; } };
