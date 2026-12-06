--244b9a5cea6e1bc7e99e32346b451801497b28649c3a41f1566eb2ed3110
Content-Disposition: form-data; name="worker.js"

export default {
  async fetch(request) {
    const { pathname } = new URL(request.url);
    if (pathname === "/ads.txt") {
      return new Response("google.com, pub-9777611286139666, DIRECT, f08c47fec0942fa0\n", {
        headers: {
          "content-type": "text/plain; charset=utf-8",
          "cache-control": "public, max-age=300"
        }
      });
    }
    return new Response("Not found", { status: 404 });
  }
};

--244b9a5cea6e1bc7e99e32346b451801497b28649c3a41f1566eb2ed3110--
