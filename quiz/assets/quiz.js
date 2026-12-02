/* AI Evaluation Quiz. Plain JS, no build step. Needs a web server (fetch of questions/*.json). */
(function () {
  "use strict";

  var HISTORY_KEY = "aieval-quiz-history-v1";
  var LEVEL_LABEL = { L1: "L1 Awareness", L2: "L2 Working", L3: "L3 Expert" };
  var TYPE_LABEL = { single: "Multiple choice", scenario: "Scenario", multi: "Select all" };
  var LETTERS = "ABCDEF";

  var $ = function (id) { return document.getElementById(id); };
  var SVGNS = "http://www.w3.org/2000/svg";

  var nodeTitles = {};    // node id -> title (from manifest.json)
  var branches = [];      // [{id, num, title, blurb, questions: []}]
  var byId = {};          // question id -> question
  var history = {};       // question id -> {last: 0|1, right, wrong, ts}
  var session = null;

  /* ---------------------------------------------------------------- helpers */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function icon(id) {
    var s = document.createElementNS(SVGNS, "svg");
    s.setAttribute("aria-hidden", "true");
    var u = document.createElementNS(SVGNS, "use");
    u.setAttribute("href", "assets/icons.svg#" + id);
    s.appendChild(u);
    return s;
  }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function pretty(id) {
    var s = id.replace(/-/g, " ");
    return s.charAt(0).toUpperCase() + s.slice(1);
  }
  function show(id) {
    ["setupScreen", "quizScreen", "resultsScreen"].forEach(function (s) {
      $(s).classList.toggle("hidden", s !== id);
    });
    window.scrollTo(0, 0);
  }
  function branchOf(q) { return branches.filter(function (b) { return b.id === q.branch; })[0]; }
  function tint(node, b) { node.style.setProperty("--bc", "var(--b" + b.num + ")"); }

  /* ---------------------------------------------------------------- theme */
  function currentTheme() {
    return document.documentElement.dataset.theme ||
      (window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }
  $("themeBtn").addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) { /* private mode */ }
  });

  /* ---------------------------------------------------------------- history */
  function loadHistory() {
    try { history = JSON.parse(localStorage.getItem(HISTORY_KEY)) || {}; } catch (e) { history = {}; }
  }
  function saveHistory() {
    try { localStorage.setItem(HISTORY_KEY, JSON.stringify(history)); } catch (e) { /* ignore */ }
  }
  function record(q, ok) {
    var h = history[q.id] || { right: 0, wrong: 0 };
    h.last = ok ? 1 : 0;
    if (ok) h.right++; else h.wrong++;
    h.ts = Date.now();
    history[q.id] = h;
    saveHistory();
  }

  /* ---------------------------------------------------------------- loading */
  function fail(msg) {
    var box = $("loadError");
    box.classList.remove("hidden");
    box.textContent = "";
    box.appendChild(el("h2", null, "The question bank could not be loaded"));
    box.appendChild(el("p", null, msg));
    box.appendChild(el("p", null, "This page reads its questions with fetch(), so it must be served over http rather than opened as a file. From the repository root run:  python -m http.server 8000  and open http://localhost:8000/quiz/"));
  }

  function load() {
    fetch("questions/manifest.json").then(function (r) {
      if (!r.ok) throw new Error("manifest.json: HTTP " + r.status);
      return r.json();
    }).then(function (man) {
      nodeTitles = man.nodes || {};
      return Promise.all(man.branches.map(function (b) {
        return fetch("questions/" + b.id + ".json").then(function (r) {
          if (!r.ok) throw new Error(b.id + ".json: HTTP " + r.status);
          return r.json();
        }).then(function (d) { return { meta: b, data: d }; });
      }));
    }).then(function (parts) {
      parts.forEach(function (p) {
        var b = {
          id: p.meta.id, num: p.meta.id.slice(0, 2), title: p.meta.title,
          blurb: p.meta.blurb || "", questions: p.data.questions
        };
        b.questions.forEach(function (q) { q.branch = b.id; byId[q.id] = q; });
        branches.push(b);
      });
      loadHistory();
      buildSetup();
      show("setupScreen");
    }).catch(function (e) {
      fail(String(e && e.message || e));
    });
  }

  /* ---------------------------------------------------------------- setup */
  function selectedLevel() { return document.querySelector("input[name=level]:checked").value; }
  function selectedPool() { return document.querySelector("input[name=pool]:checked").value; }
  function checkedBranches() {
    return branches.filter(function (b) { return $("t-" + b.id).checked; });
  }
  function inPool(q, level, pool) {
    if (level !== "all" && q.level !== level) return false;
    if (pool === "missed") {
      var h = history[q.id];
      return !h || h.last === 0;
    }
    return true;
  }
  function pooled(bs, level, pool) {
    var out = [];
    bs.forEach(function (b) {
      b.questions.forEach(function (q) { if (inPool(q, level, pool)) out.push(q); });
    });
    return out;
  }

  function buildSetup() {
    var total = branches.reduce(function (n, b) { return n + b.questions.length; }, 0);
    $("setupLede").textContent = total + " questions across " + branches.length +
      " topics, one per branch of the map. Feedback and an explanation follow every answer, with a link back to the concept.";
    var list = $("topicList");
    list.textContent = "";
    branches.forEach(function (b) {
      var row = el("label", "topic-row");
      row.htmlFor = "t-" + b.id;
      tint(row, b);
      var cb = el("input"); cb.type = "checkbox"; cb.id = "t-" + b.id; cb.checked = true;
      cb.addEventListener("change", refreshSetup);
      var ic = icon("b" + b.num); ic.setAttribute("class", "bico");
      var tt = el("div", "tt");
      tt.appendChild(el("b", null, b.num + "  " + b.title));
      tt.appendChild(el("span", null, b.blurb));
      var cnt = el("span", "count"); cnt.id = "c-" + b.id;
      row.appendChild(cb); row.appendChild(ic); row.appendChild(tt); row.appendChild(cnt);
      list.appendChild(row);
    });
    refreshSetup();
  }

  function refreshSetup() {
    var level = selectedLevel(), pool = selectedPool();
    branches.forEach(function (b) {
      var n = b.questions.filter(function (q) { return inPool(q, level, pool); }).length;
      $("c-" + b.id).textContent = n;
      $("c-" + b.id).parentNode.classList.toggle("empty", n === 0);
    });
    var avail = pooled(checkedBranches(), level, pool).length;
    $("maxQHint").textContent = "of " + avail + " available";
    var num = $("numQ");
    num.max = String(Math.max(avail, 1));
    if (+num.value > avail && avail > 0) num.value = avail;
    $("startBtn").disabled = avail === 0;

    // history summary
    var all = Object.keys(byId), seen = 0, missed = 0;
    all.forEach(function (id) {
      var h = history[id];
      if (h) { seen++; if (h.last === 0) missed++; }
    });
    $("poolHint").textContent = "Missed & unseen: questions you last got wrong (" + missed + ") or have not tried yet (" + (all.length - seen) + ").";
    $("historyHint").textContent = seen
      ? "Progress saved in this browser: " + seen + " of " + all.length + " questions attempted, " + (seen - missed) + " last answered correctly."
      : "Progress is saved in this browser only.";
    $("resetBtn").classList.toggle("hidden", seen === 0);
  }

  $("selectAll").addEventListener("click", function () {
    branches.forEach(function (b) { $("t-" + b.id).checked = true; }); refreshSetup();
  });
  $("selectNone").addEventListener("click", function () {
    branches.forEach(function (b) { $("t-" + b.id).checked = false; }); refreshSetup();
  });
  Array.prototype.forEach.call(document.querySelectorAll("input[name=level],input[name=pool]"), function (r) {
    r.addEventListener("change", refreshSetup);
  });
  $("resetBtn").addEventListener("click", function () {
    if (!window.confirm("Clear your saved quiz history in this browser?")) return;
    history = {}; saveHistory(); refreshSetup();
  });

  $("startBtn").addEventListener("click", function () {
    var pool = shuffle(pooled(checkedBranches(), selectedLevel(), selectedPool()));
    var n = Math.max(1, Math.min(parseInt($("numQ").value, 10) || 20, pool.length));
    startSession(pool.slice(0, n));
  });

  /* ---------------------------------------------------------------- session */
  function startSession(qs) {
    session = {
      qs: qs, i: 0, results: [], locked: false, order: [],
      shuffleOpts: $("shuffleOptions").checked
    };
    show("quizScreen");
    renderQuestion();
  }

  function renderQuestion() {
    var q = session.qs[session.i], b = branchOf(q), multi = q.type === "multi";
    session.locked = false;
    session.order = session.shuffleOpts ? shuffle(q.options.map(function (_, i) { return i; }))
                                        : q.options.map(function (_, i) { return i; });

    $("progressLabel").textContent = "Question " + (session.i + 1) + " / " + session.qs.length;
    var pct = Math.round(session.i / session.qs.length * 100);
    $("progressBar").style.width = pct + "%";
    $("progressTrack").setAttribute("aria-valuenow", String(pct));
    var right = session.results.filter(function (r) { return r.ok; }).length;
    $("scoreLive").textContent = right + "/" + session.results.length;

    var meta = $("qMeta");
    meta.textContent = "";
    var chip = el("span", "chip branch"); tint(chip, b);
    chip.appendChild(icon("b" + b.num)); chip.appendChild(document.createTextNode(b.title));
    meta.appendChild(chip);
    meta.appendChild(el("span", "chip", LEVEL_LABEL[q.level]));
    meta.appendChild(el("span", "chip", TYPE_LABEL[q.type]));

    var scn = $("qScenario");
    if (q.scenario) { scn.textContent = q.scenario; tint(scn, b); scn.classList.remove("hidden"); }
    else scn.classList.add("hidden");

    $("qText").textContent = q.question;
    $("qHint").textContent = multi ? "Select every option that applies, then submit." : "";

    var box = $("qOptions");
    box.textContent = "";
    box.classList.toggle("multi", multi);
    session.order.forEach(function (orig, pos) {
      var lab = el("label", "option");
      var inp = el("input");
      inp.type = multi ? "checkbox" : "radio";
      inp.name = "opt"; inp.value = String(orig);
      inp.addEventListener("change", onPick);
      var tag = el("span", "tag", LETTERS[pos]);
      var txt = el("span", "txt", q.options[orig]);
      var mark = icon("i-check");
      mark.setAttribute("class", "mark");
      lab.appendChild(inp); lab.appendChild(tag); lab.appendChild(txt); lab.appendChild(mark);
      box.appendChild(lab);
    });

    $("qFeedback").classList.add("hidden");
    $("submitBtn").classList.remove("hidden");
    $("submitBtn").disabled = true;
    $("nextBtn").classList.add("hidden");
    $("qText").focus({ preventScroll: true });
  }

  function chosenInputs() {
    return Array.prototype.filter.call(document.querySelectorAll("#qOptions input"), function (i) { return i.checked; });
  }
  function onPick() {
    if (session.locked) return;
    Array.prototype.forEach.call(document.querySelectorAll("#qOptions .option"), function (l) {
      l.classList.toggle("selected", l.querySelector("input").checked);
    });
    $("submitBtn").disabled = chosenInputs().length === 0;
  }

  function sameSet(a, b) {
    if (a.length !== b.length) return false;
    var s = {}; a.forEach(function (x) { s[x] = 1; });
    return b.every(function (x) { return s[x]; });
  }
  function textsFor(q, idxs) {
    return idxs.slice().sort(function (a, b) { return a - b; }).map(function (i) { return q.options[i]; });
  }
  function learnLink(q, cls) {
    var a = el("a", cls || "learn");
    a.href = "../site/nodes/" + encodeURIComponent(q.node) + ".html";
    a.target = "_blank"; a.rel = "noopener";
    a.appendChild(document.createTextNode("Learn more: " + (nodeTitles[q.node] || pretty(q.node))));
    if (!cls) a.appendChild(icon("i-arrow"));
    return a;
  }

  function submit() {
    if (session.locked || $("submitBtn").disabled) return;
    var q = session.qs[session.i];
    var chosen = chosenInputs().map(function (i) { return +i.value; });
    var ok = sameSet(chosen, q.answer);
    session.locked = true;
    session.results.push({ q: q, chosen: chosen, ok: ok });
    record(q, ok);

    Array.prototype.forEach.call(document.querySelectorAll("#qOptions .option"), function (l) {
      var inp = l.querySelector("input"), v = +inp.value;
      inp.disabled = true;
      l.classList.add("locked");
      l.classList.remove("selected");
      var isAns = q.answer.indexOf(v) !== -1;
      if (isAns) { l.classList.add("correct"); }
      else if (inp.checked) {
        l.classList.add("incorrect");
        l.querySelector(".mark use").setAttribute("href", "assets/icons.svg#i-x");
      }
    });

    var fb = $("qFeedback");
    fb.textContent = "";
    fb.className = "feedback " + (ok ? "good" : "bad");
    var verdict = ok ? "Correct" : (q.type === "multi" ? "Not quite: select every correct option and no others" : "Not quite");
    fb.appendChild(el("span", "verdict", verdict));
    fb.appendChild(el("div", null, q.explanation));
    fb.appendChild(learnLink(q));

    var right = session.results.filter(function (r) { return r.ok; }).length;
    $("scoreLive").textContent = right + "/" + session.results.length;
    var pct = Math.round((session.i + 1) / session.qs.length * 100);
    $("progressBar").style.width = pct + "%";
    $("progressTrack").setAttribute("aria-valuenow", String(pct));

    $("submitBtn").classList.add("hidden");
    var last = session.i === session.qs.length - 1;
    $("nextBtn").textContent = last ? "See results" : "Next question";
    $("nextBtn").classList.remove("hidden");
    $("nextBtn").focus({ preventScroll: true });
  }

  function next() {
    if (session.i >= session.qs.length - 1) return finish();
    session.i++;
    renderQuestion();
  }

  $("submitBtn").addEventListener("click", submit);
  $("nextBtn").addEventListener("click", next);
  $("quitBtn").addEventListener("click", function () {
    if (!session.results.length) { refreshSetup(); show("setupScreen"); return; }
    finish();
  });

  document.addEventListener("keydown", function (e) {
    if ($("quizScreen").classList.contains("hidden") || !session) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "Enter") {
      if (e.target && e.target.tagName === "BUTTON") return; // let the focused button act
      e.preventDefault();
      if (session.locked) next(); else submit();
      return;
    }
    if (session.locked) return;
    var n = parseInt(e.key, 10);
    var opts = document.querySelectorAll("#qOptions input");
    if (n >= 1 && n <= opts.length) {
      e.preventDefault();
      var inp = opts[n - 1];
      inp.checked = inp.type === "checkbox" ? !inp.checked : true;
      onPick();
    }
  });

  /* ---------------------------------------------------------------- results */
  function ring(pct) {
    var r = 54, c = 2 * Math.PI * r;
    var svg = document.createElementNS(SVGNS, "svg");
    svg.setAttribute("viewBox", "0 0 132 132");
    svg.setAttribute("aria-hidden", "true");
    function circ(cls) {
      var k = document.createElementNS(SVGNS, "circle");
      k.setAttribute("cx", "66"); k.setAttribute("cy", "66"); k.setAttribute("r", String(r));
      k.setAttribute("fill", "none"); k.setAttribute("stroke-width", "12");
      k.setAttribute("class", cls);
      return k;
    }
    var track = circ("track"), arc = circ("arc");
    arc.setAttribute("stroke-linecap", "round");
    arc.setAttribute("stroke-dasharray", c.toFixed(2));
    arc.setAttribute("stroke-dashoffset", c.toFixed(2));
    arc.setAttribute("transform", "rotate(-90 66 66)");
    var t = document.createElementNS(SVGNS, "text");
    t.setAttribute("x", "66"); t.setAttribute("y", "66");
    t.setAttribute("text-anchor", "middle"); t.setAttribute("dominant-baseline", "central");
    t.textContent = Math.round(pct) + "%";
    svg.appendChild(track); svg.appendChild(arc); svg.appendChild(t);
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { arc.setAttribute("stroke-dashoffset", (c * (1 - pct / 100)).toFixed(2)); });
    });
    return svg;
  }

  function barRow(label, right, total, bc, iconId) {
    var row = el("div", "bar-row");
    if (bc) tint(row, bc);
    var nm = el("div", "nm");
    if (iconId) nm.appendChild(icon(iconId));
    nm.appendChild(el("span", null, label));
    var tr = el("div", "tr"), fl = el("div", "fl");
    fl.style.width = (total ? right / total * 100 : 0) + "%";
    tr.appendChild(fl);
    row.appendChild(nm); row.appendChild(tr);
    row.appendChild(el("div", "n", right + "/" + total));
    return row;
  }

  function finish() {
    var res = session.results, total = res.length;
    var right = res.filter(function (r) { return r.ok; }).length;
    var pct = total ? right / total * 100 : 0;
    show("resultsScreen");
    $("ring").textContent = ""; $("ring").appendChild(ring(pct));
    $("ring").setAttribute("aria-label", Math.round(pct) + " percent correct");
    $("scoreBig").textContent = right + " / " + total;
    $("scoreSub").textContent = (total < session.qs.length ? "Ended early: " + total + " of " + session.qs.length + " answered. " : "") +
      Math.round(pct) + "% correct";

    var bb = $("byBranch"); bb.textContent = "";
    branches.forEach(function (b) {
      var rs = res.filter(function (r) { return r.q.branch === b.id; });
      if (!rs.length) return;
      bb.appendChild(barRow(b.title, rs.filter(function (r) { return r.ok; }).length, rs.length, b, "b" + b.num));
    });
    var bl = $("byLevel"); bl.textContent = "";
    ["L1", "L2", "L3"].forEach(function (lv) {
      var rs = res.filter(function (r) { return r.q.level === lv; });
      if (!rs.length) return;
      bl.appendChild(barRow(LEVEL_LABEL[lv], rs.filter(function (r) { return r.ok; }).length, rs.length, null, null));
    });

    var missed = res.filter(function (r) { return !r.ok; });
    $("retryMissedBtn").classList.toggle("hidden", missed.length === 0);
    var card = $("reviewCard"), body = $("reviewBody");
    body.textContent = "";
    card.classList.toggle("hidden", missed.length === 0);
    missed.forEach(function (r) {
      var q = r.q, b = branchOf(q);
      var it = el("div", "review-item");
      var chip = el("span", "chip branch"); tint(chip, b);
      chip.appendChild(icon("b" + b.num)); chip.appendChild(document.createTextNode(b.title + " · " + q.level));
      it.appendChild(chip);
      if (q.scenario) it.appendChild(el("div", "review-scn", q.scenario));
      it.appendChild(el("div", "review-q", q.question));
      it.appendChild(el("div", "review-your", "Your answer: " + textsFor(q, r.chosen).join("; ")));
      it.appendChild(el("div", "review-correct", "Correct: " + textsFor(q, q.answer).join("; ")));
      var ex = el("div", "review-exp", q.explanation + " ");
      ex.appendChild(learnLink(q, "learn-inline"));
      it.appendChild(ex);
      body.appendChild(it);
    });
  }

  $("retakeBtn").addEventListener("click", function () { refreshSetup(); show("setupScreen"); });
  $("retryMissedBtn").addEventListener("click", function () {
    var qs = session.results.filter(function (r) { return !r.ok; }).map(function (r) { return r.q; });
    startSession(shuffle(qs));
  });

  load();
})();
