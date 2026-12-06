// edge-worker.js
var ADSENSE_SCRIPT = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9777611286139666" crossorigin="anonymous"><\/script>';
var edge_worker_default = {
  async fetch(request, env) {
    const response = await env.ORIGIN.fetch(request);
    console.log(
      "edge hit:",
      new URL(request.url).pathname,
      "| ct:",
      response.headers.get("content-type"),
      "| status:",
      response.status
    );
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("text/html") || !response.body) {
      return response;
    }
    return new HTMLRewriter().on("head", {
      element(head) {
        head.append(ADSENSE_SCRIPT, { html: true });
        console.log("adsense injected into head");
      }
    }).transform(response);
  }
};
export {
  edge_worker_default as default
};
//# sourceMappingURL=edge-worker.js.map