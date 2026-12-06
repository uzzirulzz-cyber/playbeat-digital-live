(function () {
  var priceRe = /\$\s?\d[\d,]*(?:\.\d{1,2})?/;
  function parsePrice(s) {
    if (!s) return null;
    var m = s.replace(/,/g, '').match(/\d+(?:\.\d{1,2})?/);
    return m ? parseFloat(m[0]) : null;
  }
  function clean(t) {
    return (t || '').replace(/\s+/g, ' ').trim();
  }
  var seenUrls = {};
  // Each product card is an `.item` inside the `.trending-item` grid container.
  var cards = Array.from(document.querySelectorAll('.item')).filter(function (el) {
    return el.querySelector('.price-meta') && el.querySelector('h6.product-title a');
  });
  var products = cards.map(function (c) {
    var title = c.querySelector('h6.product-title a, .product-title a');
    var img = c.querySelector('img');
    var badge = c.querySelector('.ef-badge span, .ef-badge');
    var overlay = c.querySelector('.overlay .content');
    var region = null, platform = null;
    if (overlay) {
      Array.from(overlay.querySelectorAll('p')).forEach(function (p) {
        var txt = clean(p.innerText);
        if (/^Region:/i.test(txt)) region = txt.replace(/^Region:\s*/i, '');
        if (/^Platform:/i.test(txt)) platform = txt.replace(/^Platform:\s*/i, '');
      });
    }
    var del = c.querySelector('.price-meta del');
    var span = c.querySelector('.price-meta span');
    var stockEl = c.querySelector('.price small.stock-status, small.stock-status');
    var url = title ? title.href : (c.querySelector('a[href]') ? c.querySelector('a[href]').href : null);
    var sale = parsePrice(span ? span.innerText : null);
    var orig = parsePrice(del ? del.innerText : null);
    var disc = clean(badge ? badge.innerText : '');
    return {
      name: clean(title ? title.innerText : (img ? img.alt : '')),
      url: url,
      image: img ? (img.getAttribute('data-src') || img.src) : null,
      discount: disc,
      originalPrice: orig,
      salePrice: sale,
      region: region,
      platform: platform,
      stock: clean(stockEl ? stockEl.innerText : ''),
    };
  }).filter(function (p) {
    if (!p.name || !p.url || p.salePrice == null) return false;
    if (seenUrls[p.url]) return false;
    seenUrls[p.url] = true;
    return true;
  });

  // Pagination: find the max page number
  var maxPage = 1;
  var pag = document.querySelector('#ef-pagination');
  if (pag) {
    Array.from(pag.querySelectorAll('a.page-link')).forEach(function (a) {
      var m = (a.getAttribute('href') || '').match(/[?&]page=(\d+)/);
      if (m) maxPage = Math.max(maxPage, parseInt(m[1], 10));
    });
    Array.from(pag.querySelectorAll('li')).forEach(function (li) {
      var t = clean(li.innerText);
      if (/^\d+$/.test(t)) maxPage = Math.max(maxPage, parseInt(t, 10));
    });
  }
  var productsLabel = (document.body.innerText.match(/\d[\d,]*\s+Products/i) || [null])[0];
  return JSON.stringify({ ok: true, challenge: /Just a moment/i.test(document.title), maxPage: maxPage, productsLabel: productsLabel, count: products.length, products: products });
})();
