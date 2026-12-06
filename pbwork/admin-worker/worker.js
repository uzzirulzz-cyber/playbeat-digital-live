var admin_worker_default = {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, "") || "/";
    if (path === "/admin" || path === "/admin/") {
      return Response.redirect(url.origin + "/", 302);
    }
    const isApi =
      path.startsWith("/api/") ||
      path === "/oauth2/adsense/callback" ||
      path === "/oauth2callback" ||
      path === "/oauth2/meta/start" ||
      path === "/oauth2/meta/callback" ||
      path === "/ads.txt" ||
      path === "/health";
    if (isApi) {
      return env.MAIN.fetch(request);
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set("X-Robots-Tag", "noindex, nofollow");
    if (path === "/") out.headers.set("Cache-Control", "no-store");
    return out;
  }
};

export { admin_worker_default as default };
