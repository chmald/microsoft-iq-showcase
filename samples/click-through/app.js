/* DOM wiring only: all rendering and all wording come from IQEngine and IQ_SCENARIO. */
(function () {
  "use strict";

  var S = window.IQ_SCENARIO;
  var E = window.IQEngine;
  var ICON_BASE = "../../docs/assets/icons/";

  function $(id) { return document.getElementById(id); }

  var stage = $("stage");
  var dots = $("dots");
  var live = $("live");
  var toast = $("toast");
  var back = $("btn-back");
  var next = $("btn-next");
  var notesBtn = $("btn-notes");
  var index = 0;
  var toastTimer = 0;

  function indexFromHash() {
    var m = /step=(\d+)/.exec(window.location.hash);
    return m ? E.clampIndex(S, parseInt(m[1], 10) - 1) : 0;
  }

  function render(announce) {
    var info = E.stepInfo(S, index);
    var focusedDot = document.activeElement && dots.contains(document.activeElement)
      ? document.activeElement.getAttribute("data-step") : null;

    stage.innerHTML = E.renderStep(S, index, { iconBase: ICON_BASE, notes: true });
    stage.scrollTop = 0;
    dots.innerHTML = E.renderDots(S, index);
    if (focusedDot) {
      var again = dots.querySelector('[data-step="' + focusedDot + '"]');
      if (again) again.focus();
    }

    $("step-count").textContent = "Step " + info.n + " of " + info.total;
    $("step-title").textContent = info.title;
    $("step-caption").textContent = info.caption;
    back.disabled = index === 0;
    next.textContent = index === info.total - 1 ? "Restart" : "Next";

    if (announce) {
      live.textContent = "Step " + info.n + " of " + info.total + ": " + info.title + ". " + info.caption;
    }
    var hash = "#step=" + info.n;
    if (window.location.hash !== hash) {
      try { window.history.replaceState(null, "", hash); } catch (e) { window.location.hash = hash; }
    }
  }

  function go(i, announce) {
    index = E.clampIndex(S, i);
    render(announce !== false);
  }

  function showToast(text) {
    toast.textContent = text;
    toast.hidden = false;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toast.hidden = true; }, 2800);
  }

  function toggleNotes() {
    var open = document.body.classList.toggle("notes-open");
    notesBtn.setAttribute("aria-pressed", open ? "true" : "false");
  }

  function setLinked(id, on) {
    var items = stage.querySelectorAll('.ev[data-id="' + id + '"]');
    for (var i = 0; i < items.length; i++) items[i].classList.toggle("is-linked", on);
  }

  function onKey(e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.tagName === "SELECT" || t.isContentEditable)) return;
    var k = e.key;
    var handled = true;
    if (k === "ArrowRight") go(index + 1);
    else if (k === "ArrowLeft") go(index - 1);
    else if (k === "Home") go(0);
    else if (k === "End") go(E.stepCount(S) - 1);
    else if (k >= "1" && k <= "9") go(parseInt(k, 10) - 1);
    else if (k === "0") go(9);
    else if (k === "n" || k === "N") toggleNotes();
    else if (k === "r" || k === "R") go(0);
    else handled = false;
    if (handled) e.preventDefault();
  }

  function init() {
    document.title = S.meta.title;
    $("title").textContent = S.meta.title;
    $("subtitle").textContent = S.meta.subtitle;
    $("badge").textContent = S.meta.syntheticNotice;

    next.addEventListener("click", function () {
      go(index === E.stepCount(S) - 1 ? 0 : index + 1);
    });
    back.addEventListener("click", function () { go(index - 1); });
    notesBtn.addEventListener("click", toggleNotes);
    dots.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-step]") : null;
      if (b) go(parseInt(b.getAttribute("data-step"), 10) - 1);
    });
    stage.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-sim]") : null;
      if (b) showToast(S.meta.simulatedNotice);
    });
    stage.addEventListener("mouseover", function (e) {
      var c = e.target.closest ? e.target.closest("[data-cite]") : null;
      if (c) setLinked(c.getAttribute("data-cite"), true);
    });
    stage.addEventListener("mouseout", function (e) {
      var c = e.target.closest ? e.target.closest("[data-cite]") : null;
      if (c) setLinked(c.getAttribute("data-cite"), false);
    });
    stage.addEventListener("focusin", function (e) {
      var c = e.target.closest ? e.target.closest("[data-cite]") : null;
      if (c) setLinked(c.getAttribute("data-cite"), true);
    });
    stage.addEventListener("focusout", function (e) {
      var c = e.target.closest ? e.target.closest("[data-cite]") : null;
      if (c) setLinked(c.getAttribute("data-cite"), false);
    });
    document.addEventListener("keydown", onKey);
    window.addEventListener("hashchange", function () {
      var i = indexFromHash();
      if (i !== index) go(i);
    });

    index = indexFromHash();
    render(false);
  }

  init();
})();
