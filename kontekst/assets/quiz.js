/* INF230 teaching workspace: quiz and recall widgets.
   Shared by every lesson. Two entry points, both pure DOM, no dependencies.

   Quiz.mount(el, spec)
     spec = { question, options: [string], correct: index, why: { index: string } }
     Scores immediately on click, locks the question, explains every choice.

   Recall.mount(el, spec)
     spec = { prompt, answer }
     A flashcard. The user must try to answer from memory before revealing.
*/

const Quiz = (function () {
  let asked = 0;
  let right = 0;

  function renderTally() {
    document.querySelectorAll("[data-quiz-tally]").forEach(function (el) {
      el.textContent = right + " av " + asked + " riktig så langt.";
    });
  }

  function mount(el, spec) {
    const wrap = document.createElement("div");
    wrap.className = "quiz";

    const q = document.createElement("p");
    q.className = "quiz-q";
    q.textContent = spec.question;
    wrap.appendChild(q);

    const list = document.createElement("ul");
    list.className = "quiz-opts";
    const buttons = [];

    spec.options.forEach(function (text, i) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quiz-opt";
      btn.textContent = text;
      btn.addEventListener("click", function () {
        answer(i);
      });
      buttons.push(btn);
      li.appendChild(btn);
      list.appendChild(li);
    });
    wrap.appendChild(list);

    const fb = document.createElement("p");
    fb.className = "quiz-fb";
    fb.hidden = true;
    wrap.appendChild(fb);

    function answer(choice) {
      buttons.forEach(function (b, i) {
        b.disabled = true;
        if (i === spec.correct) b.classList.add("is-right");
        else if (i === choice) b.classList.add("is-wrong");
      });
      asked += 1;
      if (choice === spec.correct) right += 1;
      const why = (spec.why && spec.why[choice]) || "";
      fb.textContent = (choice === spec.correct ? "Riktig. " : "Ikke riktig. ") + why;
      fb.hidden = false;
      renderTally();
    }

    el.replaceWith(wrap);
  }

  function auto() {
    document.querySelectorAll("[data-quiz]").forEach(function (el) {
      mount(el, JSON.parse(el.getAttribute("data-quiz")));
    });
    renderTally();
  }

  return { mount: mount, auto: auto };
})();

const Recall = (function () {
  function mount(el, spec) {
    const wrap = document.createElement("div");
    wrap.className = "recall";

    const p = document.createElement("p");
    p.className = "recall-prompt";
    p.textContent = spec.prompt;
    wrap.appendChild(p);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "recall-btn";
    btn.textContent = "Vis svaret";
    wrap.appendChild(btn);

    const ans = document.createElement("p");
    ans.className = "recall-ans";
    ans.innerHTML = spec.answer;
    wrap.appendChild(ans);

    btn.addEventListener("click", function () {
      wrap.classList.add("is-open");
    });

    el.replaceWith(wrap);
  }

  function auto() {
    document.querySelectorAll("[data-recall]").forEach(function (el) {
      mount(el, JSON.parse(el.getAttribute("data-recall")));
    });
  }

  return { mount: mount, auto: auto };
})();

document.addEventListener("DOMContentLoaded", function () {
  Quiz.auto();
  Recall.auto();
});
