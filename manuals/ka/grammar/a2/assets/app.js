// Interactive Quiz & Checklists
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.quiz-panel[data-quiz], .ccq-panel[data-quiz]').forEach(panel => {
    const data = JSON.parse(panel.dataset.quiz || '[]');
    const items = panel.querySelectorAll('.qitem');
    const scoreLabel = panel.dataset.scoreLabel || 'Score:';
    let score = 0;

    items.forEach((item, idx) => {
      const opts = item.querySelectorAll('.qopt');
      const explain = item.querySelector('.qexplain');
      const correctIdx = data[idx].correct;

      opts.forEach((opt, oIdx) => {
        opt.addEventListener('click', () => {
          opts.forEach(o => o.style.pointerEvents = 'none');
          if (oIdx === correctIdx) {
            opt.style.background = '#dcfce7';
            opt.style.borderColor = '#22c55e';
            score++;
          } else {
            opt.style.background = '#fef2f2';
            opt.style.borderColor = '#ef4444';
            opts[correctIdx].style.background = '#dcfce7';
          }
          if (explain) explain.style.display = 'block';
          panel.querySelector('.quiz-score').textContent = `${scoreLabel} ${score} / ${data.length}`;
        });
      });
    });
  });
});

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
