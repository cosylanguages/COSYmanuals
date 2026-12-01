/* COSYlanguages · Level C1 Vocabulary Manual Interactive Assets */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flashcard').forEach(card => {
    card.setAttribute('tabindex', '0');
    const toggle = () => card.classList.toggle('flipped');
    card.addEventListener('click', toggle);
    card.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
    });
  });

  document.querySelectorAll('.mflip').forEach(card => {
    card.addEventListener('click', () => {
      card.classList.toggle('revealed');
    });
  });

  document.querySelectorAll('.checklist').forEach(box => {
    const key = 'cosy-check-en-c1-v-' + (box.dataset.key || 'default');
    const checkboxes = box.querySelectorAll('input[type="checkbox"]');
    const progressBar = box.querySelector('.check-progress');
    let barInner = box.querySelector('.check-progress-bar');
    if (progressBar && !barInner) {
      barInner = document.createElement('div');
      barInner.className = 'check-progress-bar';
      progressBar.appendChild(barInner);
    }

    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    checkboxes.forEach((cb, idx) => {
      if (saved[idx]) cb.checked = true;
      cb.addEventListener('change', () => {
        const state = Array.from(checkboxes).map(c => c.checked);
        localStorage.setItem(key, JSON.stringify(state));
        updateProgress();
      });
    });

    function updateProgress() {
      const checked = Array.from(checkboxes).filter(c => c.checked).length;
      const total = checkboxes.length;
      const pct = total ? Math.round((checked / total) * 100) : 0;
      if (barInner) barInner.style.width = pct + '%';
    }
    updateProgress();
  });

  // Diagnostic Quizzes
  document.querySelectorAll('.quiz-panel[data-quiz], .ccq-panel[data-quiz]').forEach(quiz => {
    let data;
    try { data = JSON.parse(quiz.getAttribute('data-quiz')); } catch (e) { return; }

    const qitems = quiz.querySelectorAll('.qitem');
    const scoreEl = quiz.querySelector('.quiz-score');
    const resetBtn = quiz.querySelector('.quiz-reset');
    let score = 0;

    qitems.forEach((item, qidx) => {
      const opts = item.querySelectorAll('.qopt');
      const explain = item.querySelector('.qexplain');
      const correctIdx = data[qidx] ? data[qidx].correct : 0;
      let answered = false;

      opts.forEach((opt, oidx) => {
        opt.addEventListener('click', () => {
          if (answered) return;
          answered = true;
          opts.forEach((o, idx) => {
            o.disabled = true;
            if (idx === correctIdx) o.classList.add('correct');
            else if (idx === oidx) o.classList.add('wrong');
          });
          if (oidx === correctIdx) score++;
          if (explain) explain.style.display = 'block';
          if (scoreEl) scoreEl.textContent = `Score: ${score} / ${qitems.length}`;
        });
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        score = 0;
        if (scoreEl) scoreEl.textContent = `Score: 0 / ${qitems.length}`;
        qitems.forEach(item => {
          item.querySelectorAll('.qopt').forEach(o => {
            o.disabled = false;
            o.classList.remove('correct', 'wrong');
          });
          const explain = item.querySelector('.qexplain');
          if (explain) explain.style.display = 'none';
        });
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
