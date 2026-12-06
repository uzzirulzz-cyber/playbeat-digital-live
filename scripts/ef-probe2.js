(function () {
  var card = document.querySelector('.trending-item, .item .all-content') ? document.querySelector('.trending-item') : null;
  if (!card) return JSON.stringify({ found: false });
  var ac = card.querySelector('.all-content');
  return JSON.stringify({
    found: true,
    allContentHtml: ac ? ac.outerHTML.slice(0, 1400) : null,
    priceText: card.querySelector('.price') ? card.querySelector('.price').innerText : null,
  });
})();
