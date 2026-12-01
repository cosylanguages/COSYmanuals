// COSYlanguages Monolingual Grammar Manual Interactivity Engine
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.mflip').forEach(card => {
    card.addEventListener('click', () => {
      card.classList.toggle('revealed');
      card.classList.toggle('flipped');
    });
    card.setAttribute('tabindex', '0');
    card.setAttribute('role', 'button');
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        card.classList.toggle('revealed');
        card.classList.toggle('flipped');
      }
    });
  });

  document.querySelectorAll('.quiz-panel[data-quiz], .ccq-panel[data-quiz]').forEach(panel => {
    let quizData = [];
    try {
      quizData = JSON.parse(panel.dataset.quiz || panel.getAttribute('data-quiz') || '[]');
    } catch (e) {
      return;
    }

    let scoreEl = panel.querySelector('.quiz-score');
    if (!scoreEl && quizData.length > 0) {
      const quizHead = panel.querySelector('.quiz-head');
      if (quizHead) {
        scoreEl = document.createElement('div');
        scoreEl.className = 'quiz-score';
        quizHead.appendChild(scoreEl);
      }
    }

    let score = 0;
    const refreshScore = () => {
      if (scoreEl && quizData.length > 0) {
        if(!scoreEl.dataset.prefix) scoreEl.dataset.prefix = scoreEl.textContent.replace(/0\s*\/.*$/, '');
        scoreEl.textContent = scoreEl.dataset.prefix + score + ' / ' + quizData.length;
      }
    };

    const qitems = panel.querySelectorAll('.qitem');
    const qStates = Array.from(qitems).map(() => ({ locked: false }));

    qitems.forEach((qitem, qidx) => {
      const opts = qitem.querySelectorAll('.qopt');
      const explain = qitem.querySelector('.qexplain');

      opts.forEach((opt, oidx) => {
        opt.addEventListener('click', () => {
          if (qStates[qidx].locked) return;
          qStates[qidx].locked = true;

          const correctIdx = quizData[qidx] ? quizData[qidx].correct : -1;

          opts.forEach((o, idx) => {
            o.disabled = true;
            if (idx === correctIdx) {
              o.classList.add('correct');
            } else if (idx === oidx) {
              o.classList.add('wrong', 'incorrect');
            }
          });

          if (oidx === correctIdx) {
            score++;
          }

          refreshScore();

          if (explain) {
            explain.style.display = 'block';
            explain.classList.add('show');
          }
        });
      });
    });

    refreshScore();

    const resetBtn = panel.querySelector('.quiz-reset');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        score = 0;
        qStates.forEach(s => s.locked = false);
        panel.querySelectorAll('.qopt').forEach(o => {
          o.disabled = false;
          o.classList.remove('correct', 'wrong', 'incorrect');
        });
        panel.querySelectorAll('.qexplain').forEach(e => {
          e.style.display = 'none';
          e.classList.remove('show');
        });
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
