(function () {
  'use strict';
  // Contents list starts collapsed on small screens.
  var toc = document.querySelector('.toc');
  if (toc && window.matchMedia('(max-width: 900px)').matches) toc.open = false;

  var box = document.getElementById('filters');
  if (!box) return;
  box.hidden = false;
  var q = document.getElementById('q'), count = document.getElementById('count');
  var cards = document.querySelectorAll('#cards .card-a'), tag = '';
  function apply() {
    var words = q.value.toLowerCase().trim(), n = 0;
    cards.forEach(function (c) {
      var show = (!tag || c.dataset.tags.split('|').indexOf(tag) > -1) && c.textContent.toLowerCase().indexOf(words) > -1;
      c.hidden = !show;
      if (show) n++;
    });
    count.textContent = n ? (words || tag ? n + ' of ' + cards.length + ' articles' : '') : 'No articles match. Try another word or choose All.';
  }
  q.addEventListener('input', apply);
  box.querySelectorAll('button').forEach(function (b) {
    b.addEventListener('click', function () {
      tag = b.dataset.tag;
      box.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
})();
