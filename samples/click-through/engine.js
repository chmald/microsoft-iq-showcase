/* IQEngine - pure rendering functions. No DOM access, no domain wording: every word comes from the scenario. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.IQEngine = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

  function escapeHtml(value) {
    if (value === undefined || value === null) return "";
    return String(value).replace(/[&<>"']/g, function (c) { return ESCAPES[c]; });
  }

  function stepCount(s) {
    return s.steps.length;
  }

  function clampIndex(s, index) {
    var i = parseInt(index, 10);
    if (isNaN(i)) return 0;
    return Math.max(0, Math.min(stepCount(s) - 1, i));
  }

  function iqById(s, id) {
    for (var i = 0; i < s.iqs.length; i++) if (s.iqs[i].id === id) return s.iqs[i];
    return null;
  }

  function laneStepIndex(s, iqId) {
    for (var i = 0; i < s.steps.length; i++) {
      if (s.steps[i].view === "lane" && s.steps[i].iq === iqId) return i;
    }
    return -1;
  }

  function viewIndex(s, view) {
    for (var i = 0; i < s.steps.length; i++) if (s.steps[i].view === view) return i;
    return -1;
  }

  function laneItems(s, iqId) {
    var ev = s.evidence || {};
    if (iqId === "fabric") return (ev.fabric && ev.fabric.facts) || [];
    return ev[iqId] || [];
  }

  function fabricRule(s) {
    return (s.evidence && s.evidence.fabric && s.evidence.fabric.rule) || null;
  }

  // Every citeable item, keyed by id, with the IQ that produced it.
  function evidenceIndex(s) {
    var map = {};
    s.iqs.forEach(function (iq) {
      laneItems(s, iq.id).forEach(function (item) { map[item.id] = { item: item, iq: iq.id }; });
    });
    var rule = fabricRule(s);
    if (rule) map[rule.id] = { item: rule, iq: "fabric" };
    return map;
  }

  function stepInfo(s, index) {
    var i = clampIndex(s, index);
    var st = s.steps[i];
    return {
      index: i,
      n: i + 1,
      total: stepCount(s),
      id: st.id,
      view: st.view,
      iq: st.iq || "",
      title: st.title,
      caption: st.caption || "",
      notes: st.notes || ""
    };
  }

  function laneState(s, index, iqId) {
    var view = s.steps[index].view;
    var planAt = viewIndex(s, "plan");
    var at = laneStepIndex(s, iqId);
    if (view === "answer" || view === "composition" || view === "takeaways") return "answered";
    if (view === "lane") {
      if (at === index) return "answered";
      return at >= 0 && at < index ? "answered" : "asked";
    }
    if (planAt >= 0 && index >= planAt) return "asked";
    return "idle";
  }

  function stateLabel(state) {
    return state === "answered" ? "Answered" : state === "asked" ? "Asked" : "Idle";
  }

  function icon(o, key, cls, size) {
    if (!key) return "";
    var px = size || 24;
    return '<img class="' + cls + '" src="' + escapeHtml((o.iconBase || "") + key + ".svg") +
      '" alt="" width="' + px + '" height="' + px + '">';
  }

  function chips(list, cls) {
    return (list || []).map(function (t) {
      return '<span class="chip ' + (cls || "") + '">' + escapeHtml(t) + "</span>";
    }).join("");
  }

  function citeText(item) {
    return item.cite || "[" + item.id + "]";
  }

  function staticCite(item) {
    return '<span class="cite cite--static">' + escapeHtml(citeText(item)) + "</span>";
  }

  function citeChip(s, id, idx) {
    var hit = idx[id];
    var color = hit ? iqById(s, hit.iq).color : "#484644";
    return '<span class="cite" tabindex="0" data-cite="' + escapeHtml(id) + '" style="--iq:' + escapeHtml(color) +
      '" aria-label="Evidence ' + escapeHtml(id) + '">' + escapeHtml(hit ? citeText(hit.item) : "[" + id + "]") + "</span>";
  }

  function agentGlyph() {
    return '<svg class="glyph" viewBox="0 0 32 32" width="36" height="36" aria-hidden="true" focusable="false">' +
      '<rect x="5" y="9" width="22" height="16" rx="6" fill="none" stroke="currentColor" stroke-width="2"/>' +
      '<circle cx="12" cy="17" r="2" fill="currentColor"/><circle cx="20" cy="17" r="2" fill="currentColor"/>' +
      '<path d="M16 9V5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>' +
      '<circle cx="16" cy="4" r="1.8" fill="currentColor"/></svg>';
  }

  function arrow() {
    return '<svg class="arrow" viewBox="0 0 48 12" width="48" height="12" aria-hidden="true" focusable="false">' +
      '<path d="M0 6H42" stroke="currentColor" stroke-width="2" fill="none"/>' +
      '<path d="M38 1l8 5-8 5z" fill="currentColor"/></svg>';
  }

  /* ---------- evidence ---------- */

  // mode: full (title, snippet, meta) | medium and compact (title, meta; CSS hides the meta when space is tight)
  function evidenceCard(o, item, order, mode) {
    var body = '<div class="ev__title">' + escapeHtml(item.title) + "</div>";
    if (mode === "full") body += '<p class="ev__snip">' + escapeHtml(item.snippet) + "</p>";
    body += '<div class="ev__meta">' + escapeHtml(item.meta) + "</div>";
    var px = mode === "full" ? 30 : mode === "medium" ? 24 : 20;
    return '<li class="ev ev--' + mode + '" data-id="' + escapeHtml(item.id) + '" style="--i:' + order + '"' +
      (mode === "compact" ? ' title="' + escapeHtml(item.title) + '"' : "") + ">" +
      icon(o, item.icon, "ev__icon", px) + '<div class="ev__body">' + body + "</div>" + staticCite(item) + "</li>";
  }

  function renderGraph(graph, color) {
    var nodes = graph.nodes || [];
    var byId = {};
    var maxX = 0, maxY = 0;
    nodes.forEach(function (n) {
      byId[n.id] = n;
      maxX = Math.max(maxX, n.x);
      maxY = Math.max(maxY, n.y);
    });
    var w = maxX + 52, h = maxY + 34;
    var out = '<svg class="graph" viewBox="0 0 ' + w + " " + h + '" role="img" aria-label="Entity graph: ' +
      escapeHtml(nodes.map(function (n) { return n.label; }).join(", ")) + '" focusable="false">';
    out += '<defs><marker id="gArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
      '<path d="M0 0L10 5L0 10z" fill="' + escapeHtml(color) + '"/></marker></defs>';
    (graph.edges || []).forEach(function (e) {
      var a = byId[e.from], b = byId[e.to];
      if (!a || !b) return;
      var dx = b.x - a.x, dy = b.y - a.y, len = Math.sqrt(dx * dx + dy * dy) || 1;
      var ux = dx / len, uy = dy / len;
      // Stop the line at each node's rounded rectangle (half-size 40 x 16).
      var ta = Math.min(40 / (Math.abs(ux) || 1e-6), 17 / (Math.abs(uy) || 1e-6));
      var x1 = a.x + ux * ta, y1 = a.y + uy * ta;
      var x2 = b.x - ux * (ta + 3), y2 = b.y - uy * (ta + 3);
      var mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      var horizontal = Math.abs(dy) < 4;
      out += '<line class="graph__edge" x1="' + x1.toFixed(1) + '" y1="' + y1.toFixed(1) + '" x2="' + x2.toFixed(1) +
        '" y2="' + y2.toFixed(1) + '" stroke="' + escapeHtml(color) + '" marker-end="url(#gArrow)"/>';
      out += '<text class="graph__edge-label" x="' + mx.toFixed(1) + '" y="' + (horizontal ? my - 6 : my + 3).toFixed(1) +
        '" text-anchor="' + (horizontal ? "middle" : (dx < 0 ? "end" : "start")) + '" dx="' + (horizontal ? 0 : (dx < 0 ? -8 : 8)) + '">' +
        escapeHtml(e.label) + "</text>";
    });
    nodes.forEach(function (n) {
      out += '<g class="graph__node' + (n.value ? " is-hot" : "") + '">' +
        '<rect x="' + (n.x - 40) + '" y="' + (n.y - 16) + '" width="80" height="32" rx="8" stroke="' + escapeHtml(color) + '"/>' +
        '<text x="' + n.x + '" y="' + (n.y + 5) + '" text-anchor="middle">' + escapeHtml(n.label) + "</text>";
      if (n.value) {
        out += '<rect class="graph__pill" x="' + (n.x - 32) + '" y="' + (n.y - 34) + '" width="64" height="18" rx="9"/>' +
          '<text class="graph__pill-text" x="' + n.x + '" y="' + (n.y - 21.5) + '" text-anchor="middle">' + escapeHtml(n.value) + "</text>";
      }
      out += "</g>";
    });
    return out + "</svg>";
  }

  function gateRow(action) {
    if (!action) return "";
    return '<div class="gate"><span class="gate__label">' + escapeHtml(action.label) + '</span><span class="chip chip--gate">' +
      escapeHtml(action.note) + "</span></div>";
  }

  function renderFabricBody(s, o, mode) {
    var fab = (s.evidence && s.evidence.fabric) || {};
    var facts = fab.facts || [];
    if (mode !== "full") {
      return '<ul class="evlist">' + facts.map(function (f, i) { return evidenceCard(o, f, i, mode); }).join("") + "</ul>" +
        gateRow(fab.action);
    }
    var graph = fab.graph || {};
    var rule = fab.rule
      ? '<div class="rule" style="--i:1"><div class="rule__title">' + escapeHtml(fab.rule.title) + "</div>" +
        '<p class="rule__text">' + escapeHtml(fab.rule.text) + "</p>" +
        '<div class="rule__meta"><span>' + escapeHtml(fab.rule.meta) + "</span>" + staticCite(fab.rule) + "</div></div>"
      : "";
    return '<div class="fabric">' +
      '<div class="graphbox" style="--i:0">' + (graph.label ? '<span class="chip chip--preview graphbox__tag">' + escapeHtml(graph.label) + "</span>" : "") +
      renderGraph(graph, iqById(s, "fabric").color) + "</div>" +
      '<div class="fabric__side">' + rule + gateRow(fab.action) + "</div>" +
      '<ul class="evlist" data-n="' + facts.length + '">' +
      facts.map(function (f, i) { return evidenceCard(o, f, i + 2, "full"); }).join("") + "</ul></div>";
  }

  function renderLane(s, index, iq, o) {
    var step = s.steps[index];
    var view = step.view;
    var state = laneState(s, index, iq.id);
    var active = view === "lane" && step.iq === iq.id;
    var dim = view === "lane" && !active;
    var mode = !active && state !== "answered" ? "none" : active ? "full" : view === "lane" ? "compact" : "medium";
    var cls = "lane lane--" + iq.id + " is-" + state + (active ? " is-active" : "") + (dim ? " is-dim" : "");
    var body = "";
    if (mode === "none") {
      var sub = "";
      (s.plan || []).forEach(function (p) { if (p.iq === iq.id) sub = p.subquestion; });
      body = '<div class="lane__idle">' +
        (state === "asked" ? '<p class="lane__sub">' + escapeHtml(sub) + "</p>" : "") +
        '<div class="lane__row"><span class="label">Covers</span><div class="lane__chips">' + chips(iq.provides, "chip--soft") + "</div></div>" +
        '<div class="lane__row"><span class="label">Reached via</span><div class="lane__chips">' + chips(iq.access, "chip--outline") + "</div></div>" +
        '<div class="skel" aria-hidden="true">' +
        '<div class="skel__row"><b></b><span><i></i><i></i></span></div>'.repeat(state === "asked" ? 1 : 2) + "</div></div>";
    } else if (iq.id === "fabric") {
      body = renderFabricBody(s, o, mode);
    } else {
      var items = laneItems(s, iq.id);
      body = '<ul class="evlist" data-n="' + items.length + '">' + items.map(function (it, i) {
        return evidenceCard(o, it, i, mode);
      }).join("") + "</ul>";
    }
    if ((active || view === "answer") && iq.focusNote) body += '<p class="lane__foot">' + escapeHtml(iq.focusNote) + "</p>";
    return '<article class="' + cls + '" data-iq="' + iq.id + '" style="--iq:' + escapeHtml(iq.color) + '"' +
      (dim ? ' aria-disabled="true"' : "") + ">" +
      '<header class="lane__head">' + icon(o, iq.icon, "lane__icon", 34) +
      '<h3 class="lane__name">' + escapeHtml(iq.name) + "</h3>" +
      '<span class="chip chip--state chip--' + state + '">' + stateLabel(state) + "</span>" +
      '<p class="lane__asks">' + escapeHtml(iq.asks) + "</p></header>" +
      '<div class="lane__body">' + body + "</div></article>";
  }

  /* ---------- conversation column ---------- */

  function renderPlan(s, index, o, compact) {
    var view = s.steps[index].view;
    var items = (s.plan || []).map(function (p, n) {
      var iq = iqById(s, p.iq);
      var at = laneStepIndex(s, p.iq);
      var status = view === "answer" || (at >= 0 && at < index) ? "done"
        : view === "lane" && at === index ? "active" : "todo";
      var mark = status === "done" ? "&#10003;" : String(n + 1);
      return '<li class="plan__item is-' + status + '" style="--iq:' + escapeHtml(iq ? iq.color : "#484644") + '">' +
        '<span class="plan__mark" aria-hidden="true">' + mark + "</span>" +
        '<span class="plan__iq">' + (compact || !iq ? "" : icon(o, iq.icon, "plan__icon", 24)) +
        escapeHtml(iq ? iq.name : p.iq) + "</span>" +
        (compact ? "" : '<span class="plan__q">' + escapeHtml(p.subquestion) + "</span>") + "</li>";
    }).join("");
    var size = compact ? " plan--compact" : view === "plan" ? " plan--big" : "";
    return '<div class="card plan' + size + '"><h4 class="card__title">Agent plan</h4><ol class="plan__list">' + items + "</ol></div>";
  }

  function renderTray(s, index, o) {
    var view = s.steps[index].view;
    var step = s.steps[index];
    var rows = s.iqs.map(function (iq) {
      var state = laneState(s, index, iq.id);
      var items = laneItems(s, iq.id).slice();
      if (iq.id === "fabric" && fabricRule(s)) items.push(fabricRule(s));
      var done = state === "answered";
      var n = items.length;
      return '<li class="tray__item is-' + (done ? "answered" : "waiting") +
        (view === "lane" && step.iq === iq.id ? " is-active" : "") + '" style="--iq:' + escapeHtml(iq.color) + '">' +
        icon(o, iq.icon, "tray__icon", 28) + '<div class="tray__main"><div class="tray__top"><strong class="tray__name">' +
        escapeHtml(iq.name) + '</strong><span class="tray__count">' +
        (done ? n + (n === 1 ? " result" : " results") : "Waiting") + "</span></div>" +
        '<div class="tray__cites">' + (done ? items.map(staticCite).join("") : "") + "</div></div></li>";
    }).join("");
    return '<div class="card tray"><h4 class="card__title">Evidence collected</h4><ul class="tray__list">' + rows + "</ul></div>";
  }

  function renderContext(s, o) {
    var m = s.meta || {};
    var rows = s.iqs.map(function (iq) {
      return '<li style="--iq:' + escapeHtml(iq.color) + '">' + icon(o, iq.icon, "context__icon", 28) +
        "<div><strong>" + escapeHtml(iq.name) + "</strong><span>" + escapeHtml(iq.asks) + "</span></div></li>";
    }).join("");
    return '<div class="card context"><h4 class="card__title">Signed-in user</h4>' +
      '<div class="context__id">' + icon(o, "users", "context__user", 34) + "<div><strong>" + escapeHtml(m.persona) +
      "</strong><p>" + escapeHtml((s.composition || {}).identityNote) + "</p></div></div>" +
      '<h4 class="card__title">Available to the agent</h4><ul class="context__iqs">' + rows + "</ul></div>";
  }

  function renderAnswer(s) {
    var idx = evidenceIndex(s);
    var a = s.answer || {};
    function cites(list) { return (list || []).map(function (c) { return citeChip(s, c, idx); }).join(""); }
    var points = (a.points || []).map(function (p) {
      return "<li>" + escapeHtml(p.text) + " " + cites(p.cites) + "</li>";
    }).join("");
    var actions = (a.actions || []).map(function (act, i) {
      return '<li class="act" data-action="' + i + '"><div class="act__text"><span class="act__label">' + escapeHtml(act.label) +
        "</span>" + cites(act.cites) + "</div>" +
        '<div class="act__btns" role="group" aria-label="Decision for: ' + escapeHtml(act.label) + '">' +
        '<button type="button" class="btn btn--primary btn--sm" data-sim="approve">Approve</button>' +
        '<button type="button" class="btn btn--sm" data-sim="edit">Edit</button>' +
        '<button type="button" class="btn btn--sm" data-sim="decline">Decline</button></div></li>';
    }).join("");
    return '<div class="card answer"><h4 class="card__title">Answer</h4>' +
      '<p class="answer__summary">' + escapeHtml(a.summary) + "</p>" +
      '<ul class="answer__points">' + points + "</ul>" +
      '<h5 class="answer__sub">Recommended actions <span class="chip chip--gate">Needs approval</span></h5>' +
      '<ul class="answer__actions">' + actions + "</ul>" +
      '<p class="answer__note">' + escapeHtml(a.approvalNote) + "</p></div>";
  }

  function renderConvo(s, index, o) {
    var view = s.steps[index].view;
    var m = s.meta || {};
    var out = '<div class="who">' + icon(o, "users", "who__icon", 22) + "<span><strong>" + escapeHtml(m.persona) +
      "</strong> - " + escapeHtml(m.company) + "</span></div>";
    out += '<div class="bubble bubble--user' + (view === "ask" ? " bubble--hero" : "") + '"><p>' + escapeHtml(s.question) + "</p></div>";
    if (view === "ask") out += renderContext(s, o);
    if (view === "plan") out += renderPlan(s, index, o, false);
    if (view === "lane") out += renderPlan(s, index, o, false) + renderTray(s, index, o);
    if (view === "answer") out += renderPlan(s, index, o, true) + renderAnswer(s);
    return out;
  }

  /* ---------- full-width views ---------- */

  function renderIntro(s, o) {
    var m = s.meta || {};
    var cards = s.iqs.map(function (iq, i) {
      var demo = laneItems(s, iq.id).map(function (it) {
        return "<li>" + icon(o, it.icon, "iqcard__mini", 18) + "<span>" + escapeHtml(it.title) + "</span></li>";
      }).join("");
      return '<article class="iqcard" style="--iq:' + escapeHtml(iq.color) + ";--i:" + i + '">' +
        '<header class="iqcard__head">' + icon(o, iq.icon, "iqcard__icon", 40) +
        '<h3 class="iqcard__name">' + escapeHtml(iq.name) + "</h3></header>" +
        '<p class="iqcard__asks">' + escapeHtml(iq.asks) + "</p>" +
        '<p class="iqcard__def">' + escapeHtml(iq.definition) + "</p>" +
        '<div class="iqcard__row"><span class="label">Covers</span><div class="chips">' + chips(iq.provides, "chip--soft") + "</div></div>" +
        '<div class="iqcard__row"><span class="label">Reached via</span><div class="chips">' + chips(iq.access, "chip--outline") + "</div></div>" +
        (iq.focusNote ? '<p class="iqcard__note">' + escapeHtml(iq.focusNote) + "</p>" : "") +
        '<div class="iqcard__demo"><span class="label">In this demo</span><ul>' + demo + "</ul></div></article>";
    }).join("");
    return '<div class="intro"><div class="intro__hero"><div><p class="eyebrow">Microsoft IQ</p>' +
      '<p class="intro__def">' + escapeHtml(m.microsoftIq) + "</p></div>" +
      '<p class="intro__q"><span class="label">Today\'s question</span>' + escapeHtml(s.question) + "</p></div>" +
      '<div class="iqgrid">' + cards + "</div></div>";
  }

  function protocolChips(list) {
    return '<div class="diag__chips">' + chips(list, "chip--proto") + "</div>";
  }

  function previewChip(flag) {
    return flag ? '<span class="chip chip--preview">Preview</span>' : "";
  }

  function agentBox(p) {
    return '<div class="diag__agent">' + agentGlyph() + "<strong>Agent</strong>" +
      (p.agentNote ? "<span>" + escapeHtml(p.agentNote) + "</span>" : "") + "</div>";
  }

  function renderFan(s, p, o) {
    var rows = (p.targets || []).map(function (t) {
      var iq = iqById(s, t.iq);
      return '<div class="diag__row" style="--iq:' + escapeHtml(iq.color) + '">' + protocolChips(t.protocols) + arrow() +
        '<div class="diag__node">' + icon(o, iq.icon, "diag__icon", 32) +
        '<span class="diag__nm"><strong>' + escapeHtml(iq.name) + "</strong><em>" + escapeHtml(iq.asks) + "</em></span>" +
        previewChip(t.preview) + "</div></div>";
    }).join("");
    return '<div class="diag diag--fan">' + agentBox(p) + '<div class="diag__rows">' + rows + "</div></div>";
  }

  function renderHub(s, p, o) {
    var hub = p.hub || {};
    var hubIq = iqById(s, hub.iq) || { color: "#484644", icon: "" };
    var stages = (hub.stages || []).map(function (t) { return "<li>" + escapeHtml(t) + "</li>"; }).join("");
    var rows = (p.sources || []).map(function (src) {
      var iq = iqById(s, src.iq);
      return '<div class="diag__row diag__row--src" style="--iq:' + escapeHtml(iq.color) + '">' +
        '<div class="diag__node">' + icon(o, iq.icon, "diag__icon", 28) + '<span class="diag__nm"><strong>' +
        escapeHtml(src.label) + "</strong></span>" + previewChip(src.preview) + "</div></div>";
    }).join("");
    return '<div class="diag diag--hub">' + agentBox(p) +
      '<div class="diag__link">' + protocolChips(hub.protocols) + arrow() + "</div>" +
      '<div class="diag__hub" style="--iq:' + escapeHtml(hubIq.color) + '"><div class="diag__hubhead">' +
      icon(o, hubIq.icon, "diag__icon", 34) + "<strong>" + escapeHtml(hub.label) + "</strong></div>" +
      "<span>" + escapeHtml(hub.detail) + "</span>" + (stages ? '<ol class="diag__stages">' + stages + "</ol>" : "") + "</div>" +
      '<div class="diag__rows">' + (p.sourcesLabel ? '<p class="diag__label">' + escapeHtml(p.sourcesLabel) + "</p>" : "") +
      rows + "</div></div>";
  }

  function renderComposition(s, o) {
    var c = s.composition || {};
    var cards = (c.patterns || []).map(function (p, i) {
      var steps = (p.steps || []).map(function (t) { return "<li>" + escapeHtml(t) + "</li>"; }).join("");
      return '<article class="pattern" style="--i:' + i + '"><header class="pattern__head"><span class="pattern__badge">' +
        escapeHtml(p.id) + '</span><h3 class="pattern__title">' + escapeHtml(p.title) + "</h3></header>" +
        '<p class="pattern__sum">' + escapeHtml(p.summary) + "</p>" +
        (p.hub ? renderHub(s, p, o) : renderFan(s, p, o)) +
        '<ol class="pattern__steps">' + steps + "</ol></article>";
    }).join("");
    return '<div class="compose"><div class="patterns">' + cards + "</div>" +
      '<div class="idnote">' + icon(o, "users", "idnote__icon", 30) + "<p>" + escapeHtml(c.identityNote) + "</p>" +
      '<p class="idnote__status">' + escapeHtml(c.statusNote) + "</p></div></div>";
  }

  function renderTakeaways(s, o) {
    var cards = (s.takeaways || []).map(function (t, i) {
      var iq = iqById(s, t.iq);
      var used = laneItems(s, t.iq).slice();
      if (t.iq === "fabric" && fabricRule(s)) used.push(fabricRule(s));
      var list = used.map(function (it) {
        return "<li>" + (it.icon ? icon(o, it.icon, "take__mini", 20) : '<span class="take__mini"></span>') +
          "<span>" + escapeHtml(it.title) + "</span>" + staticCite(it) + "</li>";
      }).join("");
      return '<article class="take" style="--iq:' + escapeHtml(iq.color) + ";--i:" + i + '">' +
        '<header class="take__head">' + icon(o, iq.icon, "take__icon", 40) + "<div><h3>" + escapeHtml(iq.name) +
        '</h3><p class="take__asks">' + escapeHtml(iq.asks) + "</p></div></header>" +
        "<p>" + escapeHtml(t.text) + "</p>" +
        '<div class="take__used"><span class="label">Used in this answer</span><ul>' + list + "</ul></div></article>";
    }).join("");
    var links = (s.links || []).map(function (l) {
      return '<li><a href="' + escapeHtml(l.href) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(l.label) + "</a>" +
        (l.note ? "<span>" + escapeHtml(l.note) + "</span>" : "") + "</li>";
    }).join("");
    return '<div class="takeaways"><div class="takegrid">' + cards + "</div>" +
      '<aside class="docs"><div><h3>Learn more</h3><ul>' + links + "</ul></div>" +
      '<div class="docs__calls"><p>' + escapeHtml((s.composition || {}).identityNote) + "</p><p>" +
      escapeHtml((s.answer || {}).approvalNote) + "</p></div></aside></div>";
  }

  /* ---------- public API ---------- */

  function renderStep(s, index, opts) {
    var o = opts || {};
    var i = clampIndex(s, index);
    var step = s.steps[i];
    var view = step.view;
    var body;
    if (view === "intro") body = renderIntro(s, o);
    else if (view === "composition") body = renderComposition(s, o);
    else if (view === "takeaways") body = renderTakeaways(s, o);
    else {
      body = '<div class="ws ws--' + escapeHtml(view) + '"><section class="convo" aria-label="Conversation">' +
        renderConvo(s, i, o) + "</section>" +
        '<section class="lanes"' + (view === "lane" ? ' data-focus="' + escapeHtml(step.iq) + '"' : "") + ' aria-label="The four IQs">' +
        s.iqs.map(function (iq) { return renderLane(s, i, iq, o); }).join("") + "</section></div>";
    }
    var notes = o.notes
      ? '<aside class="notes" id="notes" aria-label="Presenter notes"><h4>Presenter notes</h4><p>' + escapeHtml(step.notes) + "</p></aside>"
      : "";
    return '<div class="view view--' + escapeHtml(view) + '" data-step-id="' + escapeHtml(step.id) + '">' + body + "</div>" + notes;
  }

  function renderDots(s, index) {
    return s.steps.map(function (st, i) {
      return '<button type="button" class="dot' + (i === index ? " is-current" : i < index ? " is-done" : "") +
        '" data-step="' + (i + 1) + '" aria-label="Go to step ' + (i + 1) + ": " + escapeHtml(st.title) + '"' +
        (i === index ? ' aria-current="step"' : "") + "></button>";
    }).join("");
  }

  return {
    escapeHtml: escapeHtml,
    stepCount: stepCount,
    clampIndex: clampIndex,
    stepInfo: stepInfo,
    renderStep: renderStep,
    renderDots: renderDots,
    evidenceIndex: evidenceIndex,
    laneState: laneState
  };
});
