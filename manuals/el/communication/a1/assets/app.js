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
