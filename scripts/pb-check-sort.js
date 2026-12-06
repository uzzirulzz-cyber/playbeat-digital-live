(function () {
  var lbl = Array.from(document.querySelectorAll('p')).find(function (p) { return p.innerText.startsWith('Showing'); });
  var ps = Array.from(document.querySelectorAll('article')).slice(0, 6).map(function (a) {
    var m = a.innerText.match(/\$[\d.]+/);
    return m ? m[0] : null;
  });
  return JSON.stringify({ label: lbl ? lbl.innerText : '', firstPrices: ps });
})();
