// COSYlanguages Russian Vocabulary Manual Interactivity
document.addEventListener("DOMContentLoaded", () => {
  // Flashcard flip
  document.querySelectorAll(".flashcard").forEach((card) => {
    card.setAttribute("tabindex", "0");
    const toggle = () => card.classList.toggle("flipped");
    card.addEventListener("click", toggle);
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); }
    });
  });
  // Checklist Persistence
  const checklist = document.querySelector(".checklist");
  if (checklist) {
    const key = "cosy_ru_vocab_" + (checklist.dataset.key || "default");
    const saved = JSON.parse(localStorage.getItem(key) || "[]");
    const checkboxes = checklist.querySelectorAll("input[type='checkbox']");
    checkboxes.forEach((cb, idx) => {
      if (saved[idx]) cb.checked = true;
      cb.addEventListener("change", () => {
        const state = Array.from(checkboxes).map(c => c.checked);
        localStorage.setItem(key, JSON.stringify(state));
      });
    });
  }

  // Quiz Panel Logic
  const quizPanels = document.querySelectorAll(".quiz-panel");
  quizPanels.forEach(panel => {
    const config = JSON.parse(panel.dataset.quiz || "[]");
    const scoreEl = panel.querySelector(".quiz-score");
    let score = 0;

    const qitems = panel.querySelectorAll(".qitem");
    qitems.forEach((qitem, qidx) => {
      const targetConfig = config[qidx] || { correct: 0 };
      const opts = qitem.querySelectorAll(".qopt");
      const explain = qitem.querySelector(".qexplain");

      opts.forEach((opt, oidx) => {
        opt.addEventListener("click", () => {
          if (qitem.classList.contains("answered")) return;
          qitem.classList.add("answered");

          if (oidx === targetConfig.correct) {
            opt.classList.add("correct");
            score++;
            if (scoreEl) scoreEl.textContent = `Счёт: ${score} / ${qitems.length}`;
          } else {
            opt.classList.add("wrong");
            opts[targetConfig.correct].classList.add("correct");
          }
          if (explain) explain.style.display = "block";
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
