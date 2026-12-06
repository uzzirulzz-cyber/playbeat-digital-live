(function () {
  var seen = {};
  var out = [];
  Array.from(document.querySelectorAll('a[href]')).forEach(function (a) {
    var h = a.href || '';
    if (!/^https:\/\/www\.electronicfirst\.com\//.test(h)) return;
    var path = h.replace(/^https:\/\/www\.electronicfirst\.com\//, '').replace(/\/$/, '').split('?')[0].split('#')[0];
    if (!path || path.length === 0) return;
    // exclude obvious non-listing pages
    if (/^(login|register|dashboard|cart|checkout|support|contact|about|faq|terms|privacy|refund|my-account)/i.test(path)) return;
    // exclude product-detail-like pages (very long slugs are fine to include — they're category slugs too in many cases)
    if (seen[path]) return;
    seen[path] = true;
    out.push({ path: path, text: (a.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 60) });
  });
  return JSON.stringify({ count: out.length, links: out });
})();
