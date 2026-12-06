(function () {
  var all = Array.from(document.querySelectorAll('div, li, article, section'));
  var priceRe = /\$\s?\d[\d,]*\.?\d*/;
  var cands = all.filter(function (d) {
    if (!d.querySelector('img')) return false;
    if (!priceRe.test(d.textContent)) return false;
    if (!/-\d+%/.test(d.textContent)) return false;
    return true;
  });
  cands.sort(function (a, b) { return a.textContent.length - b.textContent.length; });
  var card = cands[0];
  if (!card) return JSON.stringify({ found: false, bodySnippet: document.body.innerText.slice(0, 300) });
  var node = card;
  for (var i = 0; i < 6; i++) {
    if (node.parentElement && node.parentElement.querySelector('a[href]')) {
      var link = node.parentElement.querySelector('a[href]');
      if (link && link.getAttribute('href') && link.getAttribute('href').indexOf('#') !== 0) { node = node.parentElement; break; }
    }
    if (!node.parentElement) break;
    node = node.parentElement;
  }
  return JSON.stringify({
    found: true,
    cardCount: cands.length,
    className: node.className || node.tagName,
    childClasses: Array.from(node.querySelectorAll('[class]')).slice(0, 15).map(function (e) { return e.tagName + '.' + String(e.className).split(' ').slice(0, 2).join('.'); }),
    html: node.outerHTML.slice(0, 1200),
  });
})();
