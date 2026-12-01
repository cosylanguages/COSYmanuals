// COSYlanguages Monolingual Grammar Manual Interactivity Engine
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.mflip').forEach(card => {
    card.addEventListener('click', () => card.classList.toggle('revealed'));
  });

  document.querySelectorAll('.quiz-panel[data-quiz], .ccq-panel[data-quiz]').forEach(panel => {
    let quizData = [];
    try { quizData = JSON.parse(panel.dataset.quiz || '[]'); } catch (e) { return; }
    const scoreEl = panel.querySelector('.quiz-score');
    const prefix = scoreEl ? scoreEl.textContent.replace(/0\s*\/.*$/, '') : '';
    let score = 0;
    function refreshScore() {
      if (scoreEl) scoreEl.textContent = prefix + score + ' / ' + quizData.length;
    }
    panel.querySelectorAll('.qitem').forEach((qitem, qidx) => {
      const opts = qitem.querySelectorAll('.qopt');
      const explain = qitem.querySelector('.qexplain');
      opts.forEach((opt, oidx) => {
        opt.addEventListener('click', () => {
          opts.forEach(o => { o.disabled = true; o.classList.remove('correct', 'wrong'); });
          if (oidx === quizData[qidx].correct) {
            opt.classList.add('correct');
            score++;
          } else {
            opt.classList.add('wrong');
            opts[quizData[qidx].correct].classList.add('correct');
          }
          refreshScore();
          if (explain) explain.style.display = 'block';
        });
      });
    });
    refreshScore();
    const resetBtn = panel.querySelector('.quiz-reset');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        score = 0;
        panel.querySelectorAll('.qopt').forEach(o => { o.disabled = false; o.classList.remove('correct', 'wrong'); });
        panel.querySelectorAll('.qexplain').forEach(e => e.style.display = 'none');
        refreshScore();
      });
    }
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
