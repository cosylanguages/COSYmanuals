// COSYlanguages Communication Manual shared scripts
(function(){
  "use strict";

  function initSearchFilter(){
    var searchInput = document.querySelector('.search-input');
    if(!searchInput) return;
    searchInput.addEventListener('input', function(){
      var q = searchInput.value.toLowerCase().trim();
      document.querySelectorAll('.part-card').forEach(function(card){
        var text = card.textContent.toLowerCase();
        if(!q || text.includes(q)){
          card.style.display = '';
        } else {
          card.style.display = 'none';
        }
      });
    });
  }

  function initChecklists(){
    document.querySelectorAll('.checklist[data-key]').forEach(function(box){
      var key = 'cosy-comm-check-' + box.getAttribute('data-key');
      var stored = {};
      try{ stored = JSON.parse(localStorage.getItem(key) || '{}'); }catch(e){}
      var items = box.querySelectorAll('.check-item');
      items.forEach(function(item, i){
        var input = item.querySelector('input');
        if(stored[i]){ item.classList.add('done'); input.checked = true; }
        item.addEventListener('click', function(e){
          if(e.target !== input){ input.checked = !input.checked; }
          item.classList.toggle('done', input.checked);
          stored[i] = input.checked;
          localStorage.setItem(key, JSON.stringify(stored));
        });
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function(){
    initSearchFilter();
    initChecklists();
  });
})();


/* Quiz engine: bind both quick-check and CCQ panels from their data-quiz key. */
(function () {
  "use strict";
  function init() {
    document.querySelectorAll('.quiz-panel[data-quiz], .ccq-panel[data-quiz]').forEach(function (panel) {
      var data;
      try { data = JSON.parse(panel.getAttribute('data-quiz')); } catch (e) { return; }
      var scoreEl = panel.querySelector('.quiz-score');
      var prefix = scoreEl ? scoreEl.textContent.replace(/0\s*\/.*$/, '') : '';
      var score = 0;
      function refresh() {
        if (scoreEl) scoreEl.textContent = prefix + score + ' / ' + data.length;
      }
      panel.querySelectorAll('.qitem').forEach(function (qEl, qi) {
        var opts = qEl.querySelectorAll('.qopt');
        var explain = qEl.querySelector('.qexplain');
        var locked = false;
        opts.forEach(function (optEl, oi) {
          optEl.addEventListener('click', function () {
            if (locked) return;
            locked = true;
            var correct = data[qi] && typeof data[qi].correct === 'number' ? data[qi].correct : 0;
            opts.forEach(function (o, idx) {
              o.disabled = true;
              if (idx === correct) o.classList.add('correct');
              else if (idx === oi) o.classList.add('wrong');
            });
            if (oi === correct) score++;
            refresh();
            if (explain) explain.classList.add('show');
          });
        });
      });
      var reset = panel.querySelector('.quiz-reset');
      if (reset) reset.addEventListener('click', function () {
        score = 0;
        panel.querySelectorAll('.qopt').forEach(function (o) {
          o.disabled = false;
          o.classList.remove('correct', 'wrong');
        });
        panel.querySelectorAll('.qexplain').forEach(function (e) { e.classList.remove('show'); });
        refresh();
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

/* Quiz completion: keep the celebration hidden until a full set is answered. */
(function () {
  'use strict';
  function sync(panel) {
    var msg = panel.querySelector('.celebration-msg');
    if (!msg) return;
    var items = panel.querySelectorAll('.qitem');
    var answered = 0;
    items.forEach(function (item) {
      if (item.querySelector('.qopt[disabled]')) answered++;
    });
    msg.classList.toggle('is-visible', items.length >= 3 && answered === items.length);
  }
  function syncAll() {
    document.querySelectorAll('.quiz-panel, .ccq-panel').forEach(sync);
  }
  document.addEventListener('click', function (event) {
    var target = event.target;
    var panel = target && target.closest ? target.closest('.quiz-panel, .ccq-panel') : null;
    if (panel) window.setTimeout(function () { sync(panel); }, 0);
  });
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', syncAll);
  } else {
    syncAll();
  }
})();
