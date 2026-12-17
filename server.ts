// Private copy of Divot Days Golf for Lester and friends. Served only at an unlisted path; nothing is indexed.
// Keep this repo private: the Poki version is the public one.
const KEY = Bun.env.PRIVATE_KEY || "";
if (!KEY) throw new Error("set PRIVATE_KEY");
const FILES: Record<string, string> = {
  "": "index.html", "index.html": "index.html", "sw.js": "sw.js", "manifest.webmanifest": "manifest.webmanifest",
  "icon-180.png": "icon-180.png", "icon-192.png": "icon-192.png", "icon-512.png": "icon-512.png",
};
// Poki reviewers get the Poki build (same game, online extras off) at its own unlisted path
const POKI_KEY = Bun.env.POKI_KEY || "";
const TYPES: Record<string, string> = { html: "text/html; charset=utf-8", js: "text/javascript", webmanifest: "application/manifest+json", png: "image/png" };
const H = { "X-Robots-Tag": "noindex, nofollow", "Cache-Control": "no-cache", "Referrer-Policy": "strict-origin-when-cross-origin" };
Bun.serve({
  port: Number(Bun.env.PORT || 3000),
  async fetch(req) {
    const u = new URL(req.url), p = u.pathname;
    if (p === "/robots.txt") return new Response("User-agent: *\nDisallow: /\n", { headers: { ...H, "Content-Type": "text/plain" } });
    if (POKI_KEY && (p === "/" + POKI_KEY || p === "/" + POKI_KEY + "/")) return new Response(Bun.file("poki-build/index.html"), { headers: { ...H, "Content-Type": "text/html; charset=utf-8" } });
    if (p === "/" + KEY) return Response.redirect(u.origin + "/" + KEY + "/" + u.search + u.hash, 301);
    if (!p.startsWith("/" + KEY + "/")) return new Response("Not found", { status: 404, headers: H });
    const file = FILES[p.slice(KEY.length + 2)];
    if (!file) return new Response("Not found", { status: 404, headers: H });
    const ext = file.split(".").pop()!;
    return new Response(Bun.file(file), { headers: { ...H, "Content-Type": TYPES[ext] || "application/octet-stream" } });
  },
});
console.log("divot days private up");
