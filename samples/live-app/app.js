/* The live Microsoft IQ app: DOM wiring and rendering. The story (prompts, options) comes from scenario.json. Every string that
   comes from a service is added as text, never as HTML. */
(function () {
  "use strict";

  var LANES = ["work", "fabric", "foundry", "web"];
  var META = {
    work: { name: "Work IQ", color: "#0078D4", icon: "m365-people.svg", asks: "How do people here work?" },
    fabric: { name: "Fabric IQ", color: "#036C70", icon: "fabric.svg", asks: "What is the live state of the business?" },
    foundry: { name: "Foundry IQ", color: "#5C2D91", icon: "foundry-iq.svg", asks: "What do our policies and documents say?" },
    web: { name: "Web IQ", color: "#A4262C", icon: "web-globe.svg", asks: "What is happening in the world right now?" }
  };
  var PREFIX = { W: "work", F: "fabric", K: "foundry", N: "web" };
  var AREAS = [
    { id: "work", text: "Signs in as you and asks Work IQ about the seed emails. Needs the Work IQ app, a saved sign-in and a billing path for the tenant." },
    { id: "web", text: "Calls Web IQ with your key and checks that every result carries a URL, so an answer can cite it." },
    { id: "foundry", text: "Asks the Azure AI Search knowledge bases through their MCP endpoint and checks the passages and sources." },
    { id: "fabric", text: "Reads the lakehouse, then asks the ontology and the data agent. This one can take up to three minutes." }
  ];
  var IDLE = {
    ready: ["", "Ready"],
    signInRequired: ["warn", "Sign in needed"],
    notConfigured: ["", "Not set up"]
  };

  var scenario = null;
  var status = null;
  var state = { promptId: "", on: {}, results: {}, timers: {}, busy: false, poll: 0, toast: 0 };
  var nodes = {};
  var verifyNodes = {};

  function $(id) { return document.getElementById(id); }

  function append(node, child) {
    if (child === null || child === undefined || child === false) return;
    if (Array.isArray(child)) { child.forEach(function (c) { append(node, c); }); return; }
    node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
  }

  function h(tag, attrs) {
    var node = document.createElement(tag);
    var keys = Object.keys(attrs || {});
    keys.forEach(function (key) {
      var value = attrs[key];
      if (value === null || value === undefined || value === false) return;
      if (key === "class") node.className = value;
      else if (key === "text") node.textContent = value;
      else if (key.slice(0, 2) === "on") node.addEventListener(key.slice(2), value);
      else node.setAttribute(key, value === true ? "" : String(value));
    });
    for (var i = 2; i < arguments.length; i++) append(node, arguments[i]);
    return node;
  }

  function api(method, path, body) {
    var options = { method: method, headers: {} };
    if (method === "POST") {
      options.headers["Content-Type"] = "application/json";
      options.headers["X-IQ-App"] = "live";
      options.body = JSON.stringify(body || {});
    }
    return fetch(path, options).then(function (response) {
      return response.json().then(function (json) {
        if (!response.ok) throw new Error(json.error || response.statusText);
        return json;
      });
    });
  }

  function toast(text) {
    var box = $("toast");
    box.textContent = text;
    box.hidden = false;
    window.clearTimeout(state.toast);
    state.toast = window.setTimeout(function () { box.hidden = true; }, 6000);
  }

  function announce(text) { $("live").textContent = text; }

  function iconFor(lane) { return h("img", { src: "/icons/" + META[lane].icon, alt: "", width: 24, height: 24 }); }

  function safeUrl(url) { return /^https?:\/\//i.test(url || ""); }

  function formatWhen(value) {
    if (!value) return "";
    var date = new Date(value);
    return isNaN(date.getTime()) ? value : date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
  }

  /* ---------- markdown from the services: bold, code, lists, tables; everything else is text ---------- */

  function inline(text) {
    var fragment = document.createDocumentFragment();
    var pattern = /(\*\*[^*]+\*\*|`[^`]+`)/g;
    var last = 0;
    var match;
    while ((match = pattern.exec(text))) {
      if (match.index > last) fragment.appendChild(document.createTextNode(text.slice(last, match.index)));
      var token = match[0];
      fragment.appendChild(token.charAt(0) === "*" ? h("strong", { text: token.slice(2, -2) }) : h("code", { text: token.slice(1, -1) }));
      last = match.index + token.length;
    }
    if (last < text.length) fragment.appendChild(document.createTextNode(text.slice(last)));
    return fragment;
  }

  function cells(row) {
    return row.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(function (cell) { return cell.trim(); });
  }

  function table(rows) {
    var head = cells(rows[0]);
    var align = cells(rows[1]).map(function (cell) { return /:$/.test(cell) ? "num" : ""; });
    var body = rows.slice(2).map(function (row) {
      return h("tr", {}, cells(row).map(function (cell, i) { return h("td", { class: align[i] || null }, inline(cell)); }));
    });
    return h("table", {}, h("thead", {}, h("tr", {}, head.map(function (cell, i) { return h("th", { class: align[i] || null }, inline(cell)); }))), h("tbody", {}, body));
  }

  function markdown(text) {
    var root = h("div", { class: "md" });
    var lines = String(text).replace(/\r/g, "").split("\n");
    var i = 0;
    var isRow = function (line) { return /^\s*\|.*\|\s*$/.test(line); };
    var isBullet = function (line) { return /^\s*[-*]\s+/.test(line); };
    var isNumber = function (line) { return /^\s*\d+[.)]\s+/.test(line); };
    while (i < lines.length) {
      var line = lines[i];
      if (!line.trim()) { i++; continue; }
      if (isRow(line) && i + 1 < lines.length && isRow(lines[i + 1]) && /^[\s|:-]+$/.test(lines[i + 1])) {
        var rows = [];
        while (i < lines.length && isRow(lines[i])) { rows.push(lines[i]); i++; }
        root.appendChild(table(rows));
        continue;
      }
      if (isBullet(line) || isNumber(line)) {
        var ordered = isNumber(line);
        var list = h(ordered ? "ol" : "ul");
        while (i < lines.length && (ordered ? isNumber(lines[i]) : isBullet(lines[i]))) {
          list.appendChild(h("li", {}, inline(lines[i].replace(/^\s*(?:[-*]|\d+[.)])\s+/, ""))));
          i++;
        }
        root.appendChild(list);
        continue;
      }
      var heading = /^#{1,4}\s+(.*)$/.exec(line);
      if (heading) { root.appendChild(h("p", { class: "md__h" }, inline(heading[1]))); i++; continue; }
      var paragraph = [];
      while (i < lines.length && lines[i].trim() && !isRow(lines[i]) && !isBullet(lines[i]) && !isNumber(lines[i]) && !/^#{1,4}\s/.test(lines[i])) {
        paragraph.push(lines[i].trim());
        i++;
      }
      root.appendChild(h("p", {}, inline(paragraph.join(" "))));
    }
    return root;
  }

  /* ---------- citations ---------- */

  function cite(id, asButton) {
    var lane = PREFIX[id.charAt(0)] || "work";
    var chip = h(asButton ? "button" : "span", { class: "cite", "data-cite": id, type: asButton ? "button" : null, text: id });
    chip.style.setProperty("--iq", META[lane].color);
    chip.setAttribute("data-iq", lane);
    return chip;
  }

  function citeChips(ids) { return (ids || []).map(function (id) { return cite(id, true); }); }

  function setLinked(id, on) {
    if (!/^[A-Z]\d+$/.test(id)) return;
    var items = document.querySelectorAll('.ev[data-id="' + id + '"]');
    for (var i = 0; i < items.length; i++) items[i].classList.toggle("is-linked", on);
  }

  function jumpTo(id) {
    if (!/^[A-Z]\d+$/.test(id)) return;
    var item = document.querySelector('.ev[data-id="' + id + '"]');
    if (item) item.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  /* ---------- lanes ---------- */

  function setPill(lane, tone, text, spinning) {
    var pill = nodes[lane].pill;
    pill.textContent = "";
    pill.setAttribute("data-tone", tone || "");
    if (spinning) pill.appendChild(h("span", { class: "spin", "aria-hidden": "true" }));
    pill.appendChild(document.createTextNode(text));
  }

  function evidenceCard(lane, item) {
    var title = safeUrl(item.url) ? h("a", { href: item.url, target: "_blank", rel: "noopener noreferrer", text: item.title }) : h("span", { text: item.title });
    var snippet = h("p", { class: "ev__snippet", "data-clamped": "true", text: item.snippet });
    var card = h("article", { class: "ev", "data-id": item.id, "data-iq": lane }, h("div", { class: "ev__head" }, cite(item.id, false), h("span", { class: "ev__title" }, title)), snippet);
    if (item.text && item.text.length > item.snippet.length + 1) {
      var more = h("button", { type: "button", class: "more", text: "Show more" });
      more.addEventListener("click", function () {
        var open = snippet.getAttribute("data-clamped") === "true";
        snippet.textContent = open ? item.text : item.snippet;
        snippet.setAttribute("data-clamped", open ? "false" : "true");
        more.textContent = open ? "Show less" : "Show more";
      });
      card.appendChild(more);
    }
    var meta = [item.source, formatWhen(item.when)].filter(Boolean).join(" \u00b7 ");
    if (meta) card.appendChild(h("p", { class: "ev__meta", text: meta }));
    return card;
  }

  function renderResult(lane, result) {
    var node = nodes[lane];
    node.body.textContent = "";
    node.call.textContent = result.request && result.request.target
      ? [result.request.protocol, result.request.target, result.request.tool].filter(Boolean).join(" \u00b7 ") : "";
    var tones = { ok: ["ok", "Answered in " + result.seconds + "s"], notConfigured: ["", "Not set up"], signInRequired: ["warn", "Sign in needed"], blocked: ["bad", "Blocked"], error: ["bad", "Error"] };
    var tone = tones[result.status] || ["bad", "Error"];
    setPill(lane, tone[0], tone[1], false);
    if (result.status !== "ok") {
      var note = h("div", { class: "note", "data-tone": result.status === "notConfigured" ? "info" : (result.status === "signInRequired" ? "" : "bad"), text: result.message || "" });
      if (result.status === "signInRequired") {
        note.appendChild(h("div", {},
          h("button", { type: "button", class: "btn btn--small", text: "Sign in", onclick: function () { signIn("browser"); } }), " ",
          h("button", { type: "button", class: "btn btn--small", text: "Use a device code", onclick: function () { signIn("device"); } })));
      }
      node.body.appendChild(note);
      return;
    }
    var items = result.evidence || [];
    var onlyAnswer = result.answer && items.length === 1 && items[0].text.trim() === result.answer.trim();
    if (onlyAnswer) {
      node.body.appendChild(h("div", { class: "sub", text: "Answer" }));
      var card = h("article", { class: "ev", "data-id": items[0].id, "data-iq": lane }, h("div", { class: "ev__head" }, cite(items[0].id, false), h("span", { class: "ev__title", text: items[0].title })), markdown(result.answer));
      node.body.appendChild(card);
    } else {
      if (result.answer) {
        node.body.appendChild(h("div", { class: "sub", text: "Answer" }));
        node.body.appendChild(markdown(result.answer));
      }
      if (items.length) node.body.appendChild(h("div", { class: "sub", text: items.length === 1 ? "Evidence" : items.length + " pieces of evidence" }));
      items.forEach(function (item) { node.body.appendChild(evidenceCard(lane, item)); });
      if (!items.length) node.body.appendChild(h("div", { class: "note", "data-tone": "info", text: result.message || "No results." }));
    }
    if (safeUrl(result.link)) {
      node.body.appendChild(h("p", { class: "ev__meta" }, h("a", { href: result.link, target: "_blank", rel: "noopener noreferrer", text: "Open in the product" })));
    }
  }

  function startTimer(lane) {
    var started = Date.now();
    var tick = function () { setPill(lane, "run", "Asking " + Math.floor((Date.now() - started) / 1000) + "s", true); };
    tick();
    window.clearInterval(state.timers[lane]);
    state.timers[lane] = window.setInterval(tick, 500);
    nodes[lane].body.textContent = "";
    nodes[lane].call.textContent = "";
  }

  function stopTimer(lane) { window.clearInterval(state.timers[lane]); }

  function idlePill(lane) {
    if (!status || state.timers[lane] && nodes[lane].pill.getAttribute("data-tone") === "run") return;
    if (state.results[lane]) return;
    var idle = IDLE[status.lanes[lane].state] || IDLE.notConfigured;
    setPill(lane, idle[0], idle[1], false);
  }

  function runLane(lane) {
    var node = nodes[lane];
    var prompt = node.prompt.value.trim();
    var failed = function (message, seconds) {
      var result = { lane: lane, name: META[lane].name, status: "error", message: message, seconds: seconds, evidence: [], request: {}, answer: "", link: "" };
      state.results[lane] = result;
      renderResult(lane, result);
      return result;
    };
    if (!prompt) return Promise.resolve(failed("There is no sub-question for this IQ.", 0));
    var started = Date.now();
    startTimer(lane);
    node.run.disabled = true;
    return api("POST", "/api/lane", { lane: lane, prompt: prompt, promptId: state.promptId })
      .then(function (result) {
        stopTimer(lane);
        state.results[lane] = result;
        renderResult(lane, result);
        announce(META[lane].name + ": " + (result.status === "ok" ? "answered" : result.message));
        return result;
      })
      .catch(function (error) { stopTimer(lane); return failed(error.message, Math.round((Date.now() - started) / 100) / 10); })
      .then(function (result) { node.run.disabled = false; return result; });
  }

  function buildLane(lane) {
    var meta = META[lane];
    var toggle = h("input", { type: "checkbox", checked: true, "aria-label": "Ask " + meta.name });
    var pill = h("span", { class: "pill" });
    var prompt = h("textarea", { rows: 3, "aria-label": meta.name + " sub-question", spellcheck: "true" });
    var run = h("button", { type: "button", class: "btn btn--small", text: "Run this IQ" });
    var call = h("div", { class: "lane__call" });
    var body = h("div", { class: "lane__body" });
    var card = h("section", { class: "lane", "data-iq": lane, "data-off": "false", "aria-label": meta.name },
      h("div", { class: "lane__head" }, iconFor(lane), h("span", { class: "lane__name", text: meta.name }), toggle),
      h("p", { class: "lane__asks", text: meta.asks }),
      h("div", { class: "lane__prompt" }, prompt),
      h("div", { class: "lane__bar" }, pill, run),
      call, body);
    card.style.setProperty("--iq", meta.color);
    toggle.addEventListener("change", function () { state.on[lane] = toggle.checked; card.setAttribute("data-off", String(!toggle.checked)); });
    run.addEventListener("click", function () { runLane(lane).then(function () { staleAnswer(); }); });
    nodes[lane] = { card: card, pill: pill, prompt: prompt, call: call, body: body, toggle: toggle, run: run };
    state.on[lane] = true;
    return card;
  }

  /* ---------- the answer ---------- */

  function clearAnswer() { var box = $("answer"); box.hidden = true; box.textContent = ""; }

  function staleAnswer() {
    var box = $("answer");
    if (box.hidden || box.querySelector(".stale")) return;
    box.appendChild(h("div", { class: "note stale", "data-tone": "info" }, "The evidence changed after this answer was written. ",
      h("button", { type: "button", class: "btn btn--small", text: "Write the answer again", onclick: function () { writeAnswer(); } })));
  }

  function renderAnswer(response) {
    var box = $("answer");
    box.textContent = "";
    box.hidden = false;
    box.appendChild(h("div", { class: "answer__head" }, h("h2", { text: "One grounded answer" }),
      h("span", { class: "pill", "data-tone": response.ok ? "ok" : "bad", text: response.ok ? "Written in " + response.seconds + "s" : "Not written" })));
    if (!response.ok) { box.appendChild(h("div", { class: "note", "data-tone": "bad", text: response.message })); return; }
    var answer = response.answer;
    if (answer.summary) box.appendChild(h("p", { class: "answer__summary", text: answer.summary }));
    if (answer.points.length) {
      box.appendChild(h("ul", { class: "points" }, answer.points.map(function (point) { return h("li", {}, point.text, " ", citeChips(point.cites)); })));
    }
    if (answer.actions.length) {
      box.appendChild(h("div", { class: "sub", text: "Proposed actions" }));
      box.appendChild(h("div", { class: "actions" }, answer.actions.map(function (action) {
        return h("div", { class: "action" }, h("span", { text: action.label }), citeChips(action.cites), h("span", { class: "tag", text: "Needs a human decision" }));
      })));
    }
    if (answer.gaps.length) {
      box.appendChild(h("div", { class: "sub", text: "What the IQs could not tell" }));
      box.appendChild(h("ul", { class: "gaps" }, answer.gaps.map(function (gap) { return h("li", { text: gap }); })));
    }
    box.appendChild(h("p", { class: "answer__foot", text: "Written by the model in your Foundry project from the evidence above. Hover or focus a citation to find its evidence. Nothing was sent or changed." }));
    box.scrollIntoView({ block: "start", behavior: "smooth" });
  }

  function writeAnswer() {
    var question = $("question").value.trim();
    var results = LANES.filter(function (lane) { return state.results[lane]; }).map(function (lane) { return state.results[lane]; });
    if (!results.length) return Promise.resolve();
    var box = $("answer");
    box.hidden = false;
    box.textContent = "";
    box.appendChild(h("div", { class: "answer__head" }, h("h2", { text: "One grounded answer" }), h("span", { class: "pill", "data-tone": "run" }, h("span", { class: "spin", "aria-hidden": "true" }), "Writing the answer")));
    return api("POST", "/api/answer", { question: question, results: results })
      .then(function (response) { renderAnswer(response); announce("The grounded answer is ready."); })
      .catch(function (error) { renderAnswer({ ok: false, message: error.message }); });
  }

  /* ---------- asking ---------- */

  function clearResults() {
    state.results = {};
    LANES.forEach(function (lane) {
      stopTimer(lane);
      nodes[lane].body.textContent = "";
      nodes[lane].call.textContent = "";
      idlePill(lane);
    });
    clearAnswer();
  }

  function ask() {
    if (state.busy) return;
    var question = $("question").value.trim();
    var wanted = LANES.filter(function (lane) { return state.on[lane]; });
    if (!question) { toast("Type a question first."); return; }
    if (!wanted.length) { toast("Turn on at least one IQ."); return; }
    state.busy = true;
    $("btn-ask").disabled = true;
    clearResults();
    var planned = Promise.resolve();
    if ($("plan-model").checked) {
      wanted.forEach(function (lane) { setPill(lane, "run", "Planning", true); });
      planned = api("POST", "/api/plan", { question: question, lanes: wanted })
        .then(function (response) { wanted.forEach(function (lane) { if (response.plan[lane]) nodes[lane].prompt.value = response.plan[lane]; }); })
        .catch(function (error) {
          toast("The model could not plan, so every IQ gets the question as typed. " + error.message);
          wanted.forEach(function (lane) { nodes[lane].prompt.value = question; });
        });
    }
    var finish = function () { state.busy = false; $("btn-ask").disabled = false; };
    planned.then(function () { return Promise.all(wanted.map(runLane)); }).then(writeAnswer).then(finish, finish);
  }

  function markPrompt(id) {
    var buttons = document.querySelectorAll(".prompt");
    for (var i = 0; i < buttons.length; i++) buttons[i].setAttribute("aria-pressed", String(buttons[i].getAttribute("data-id") === id));
  }

  function findPrompt(id) { return scenario.prompts.filter(function (item) { return item.id === id; })[0]; }

  function loadPrompt(id, run) {
    var preset = findPrompt(id);
    if (!preset || state.busy) return;
    state.promptId = id;
    $("question").value = preset.question;
    $("plan-model").checked = false;
    LANES.forEach(function (lane) {
      var used = !!(preset.lanes && preset.lanes[lane]);
      state.on[lane] = used;
      nodes[lane].toggle.checked = used;
      nodes[lane].card.setAttribute("data-off", String(!used));
      nodes[lane].prompt.value = used ? preset.lanes[lane].prompt : scenario.defaults[lane].prompt;
    });
    clearResults();
    markPrompt(id);
    $("library").classList.remove("is-open");
    if (run) ask();
  }

  function questionEdited() {
    var preset = state.promptId ? findPrompt(state.promptId) : null;
    if (!preset || $("question").value.trim() === preset.question) return;
    state.promptId = "";
    markPrompt("");
    $("plan-model").checked = true;
    LANES.forEach(function (lane) {
      var ready = !status || status.lanes[lane].state !== "notConfigured";
      state.on[lane] = ready;
      nodes[lane].toggle.checked = ready;
      nodes[lane].card.setAttribute("data-off", String(!ready));
    });
  }

  /* ---------- status and sign-in ---------- */

  function renderChips() {
    var box = $("chips");
    box.textContent = "";
    LANES.forEach(function (lane) {
      var info = status.lanes[lane];
      var label = info.state === "ready" ? "ready" : (info.state === "signInRequired" ? "sign in" : "not set up");
      var interactive = lane === "work" && info.state === "signInRequired";
      var chip = h(interactive ? "button" : "span", { class: "chip-status", "data-state": info.state, title: info.detail, type: interactive ? "button" : null },
        h("img", { src: "/icons/" + META[lane].icon, alt: "" }), META[lane].name, h("span", { class: "dot", "aria-hidden": "true" }), h("span", { text: label }));
      if (interactive) chip.addEventListener("click", function () { signIn("browser"); });
      box.appendChild(chip);
    });
    var model = status.model;
    box.appendChild(h("span", { class: "chip-status", "data-state": model.state, title: model.detail }, "Model", h("span", { class: "dot", "aria-hidden": "true" }), h("span", { text: model.state === "ready" ? (model.name || "ready") : "not set up" })));
  }

  function refreshStatus() {
    return api("GET", "/api/status").then(function (response) {
      status = response;
      renderChips();
      LANES.forEach(idlePill);
    }).catch(function (error) { toast("Could not read the app's status: " + error.message); });
  }

  function renderDevice(pending) {
    var box = $("device");
    if (!pending || pending.method !== "device" || !pending.userCode) { box.hidden = true; box.textContent = ""; return; }
    box.hidden = false;
    box.textContent = "";
    box.appendChild(h("p", {}, "Open ", h("a", { href: pending.verificationUri, target: "_blank", rel: "noopener noreferrer", text: pending.verificationUri }), " and enter the code ", h("code", { text: pending.userCode }), "."));
  }

  function pollSignIn() {
    window.clearTimeout(state.poll);
    refreshStatus().then(function () {
      var signIn = status && status.signIn;
      if (!signIn) return;
      renderDevice(signIn.pending);
      if (signIn.pending) { state.poll = window.setTimeout(pollSignIn, 1500); return; }
      if (signIn.error) toast("The sign-in did not finish: " + signIn.error);
      else if (status.lanes.work.state === "ready") toast("Signed in to Work IQ.");
    });
  }

  function signIn(method) {
    api("POST", "/api/signin", { method: method })
      .then(function () {
        toast(method === "device" ? "Follow the code shown on the page." : "A Microsoft sign-in window is opening on this machine.");
        pollSignIn();
      })
      .catch(function (error) { toast(error.message); });
  }

  /* ---------- verify ---------- */

  function tone(rowStatus) { return { PASS: "ok", WARN: "warn", FAIL: "bad" }[rowStatus] || ""; }

  function renderVerify(area, job) {
    var node = verifyNodes[area];
    var rows = job.results || [];
    node.table.textContent = "";
    if (job.message) node.table.appendChild(h("div", { class: "note", "data-tone": "bad", text: job.message }));
    if (rows.length) {
      var counts = { PASS: 0, WARN: 0, FAIL: 0, SKIP: 0 };
      rows.forEach(function (row) { counts[row.status] = (counts[row.status] || 0) + 1; });
      var summary = counts.PASS + " pass \u00b7 " + counts.WARN + " warn \u00b7 " + counts.FAIL + " fail \u00b7 " + counts.SKIP + " skip";
      node.pill.textContent = summary;
      node.pill.setAttribute("data-tone", counts.FAIL ? "bad" : (counts.WARN ? "warn" : (counts.PASS ? "ok" : "")));
      node.table.appendChild(h("table", { class: "results" },
        h("thead", {}, h("tr", {}, h("th", { text: "Result" }), h("th", { text: "Check" }), h("th", { text: "Detail" }), h("th", { text: "Time" }))),
        h("tbody", {}, rows.map(function (row) {
          return h("tr", {},
            h("td", {}, h("span", { class: "pill", "data-tone": tone(row.status), text: row.status })),
            h("td", {}, h("strong", { text: row.id }), " ", row.name),
            h("td", { class: "detail", text: row.detail || "" }),
            h("td", { text: row.seconds + "s" }));
        }))));
    } else if (!job.message) {
      node.pill.textContent = "No results";
    }
  }

  function runVerify(area) {
    var node = verifyNodes[area];
    node.run.disabled = true;
    var started = Date.now();
    var tick = window.setInterval(function () {
      node.pill.textContent = "";
      node.pill.setAttribute("data-tone", "run");
      node.pill.appendChild(h("span", { class: "spin", "aria-hidden": "true" }));
      node.pill.appendChild(document.createTextNode("Running " + Math.floor((Date.now() - started) / 1000) + "s"));
    }, 500);
    var done = function () { window.clearInterval(tick); node.run.disabled = false; };
    return api("POST", "/api/verify", { area: area }).then(function (response) {
      return new Promise(function (resolve) {
        var poll = function () {
          api("GET", "/api/verify/" + response.id).then(function (job) {
            if (job.state === "running") { window.setTimeout(poll, 2000); return; }
            done();
            renderVerify(area, job);
            resolve(job);
          }).catch(function (error) { done(); renderVerify(area, { message: error.message }); resolve(null); });
        };
        poll();
      });
    }).catch(function (error) { done(); renderVerify(area, { message: error.message }); });
  }

  function buildVerify() {
    var box = $("verify");
    AREAS.forEach(function (area) {
      var meta = META[area.id];
      var pill = h("span", { class: "pill", text: "Not run" });
      var run = h("button", { type: "button", class: "btn btn--small", text: "Run checks" });
      var tableBox = h("div");
      var card = h("section", { class: "area", "data-iq": area.id }, h("div", { class: "area__head" }, iconFor(area.id), h("h2", { text: meta.name }), pill, run), h("p", { text: area.text }), tableBox);
      card.style.setProperty("--iq", meta.color);
      run.addEventListener("click", function () { runVerify(area.id); });
      verifyNodes[area.id] = { pill: pill, run: run, table: tableBox };
      box.appendChild(card);
    });
    $("btn-verify-all").addEventListener("click", function () {
      var button = $("btn-verify-all");
      button.disabled = true;
      AREAS.reduce(function (chain, area) { return chain.then(function () { return runVerify(area.id); }); }, Promise.resolve())
        .then(function () { button.disabled = false; }, function () { button.disabled = false; });
    });
  }

  /* ---------- shell ---------- */

  function showView(name) {
    var asking = name === "ask";
    $("view-ask").hidden = !asking;
    $("view-verify").hidden = asking;
    $("tab-ask").setAttribute("aria-selected", String(asking));
    $("tab-verify").setAttribute("aria-selected", String(!asking));
  }

  function buildLibrary() {
    var box = $("library");
    var groups = [];
    scenario.prompts.forEach(function (preset) { if (groups.indexOf(preset.group) < 0) groups.push(preset.group); });
    groups.forEach(function (group) {
      box.appendChild(h("h2", { text: group }));
      scenario.prompts.filter(function (preset) { return preset.group === group; }).forEach(function (preset) {
        var used = LANES.filter(function (lane) { return preset.lanes && preset.lanes[lane]; });
        box.appendChild(h("button", { type: "button", class: "prompt", "data-id": preset.id, "aria-pressed": "false", onclick: function () { loadPrompt(preset.id, true); } },
          h("span", { class: "prompt__title", text: preset.title }),
          h("span", { class: "prompt__note", text: preset.note || "" }),
          h("span", { class: "prompt__lanes" }, used.map(function (lane) { return h("img", { src: "/icons/" + META[lane].icon, alt: META[lane].name, title: META[lane].name, width: 16, height: 16 }); }))));
      });
    });
  }

  function init(loaded) {
    scenario = loaded;
    document.title = scenario.meta.title;
    $("title").textContent = scenario.meta.title;
    $("subtitle").textContent = scenario.meta.subtitle;
    $("notice").textContent = scenario.meta.liveNotice;
    var lanes = $("lanes");
    LANES.forEach(function (lane) { lanes.appendChild(buildLane(lane)); });
    buildLibrary();
    buildVerify();
    $("btn-ask").addEventListener("click", ask);
    $("question").addEventListener("input", questionEdited);
    $("question").addEventListener("keydown", function (event) { if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) { event.preventDefault(); ask(); } });
    $("tab-ask").addEventListener("click", function () { showView("ask"); });
    $("tab-verify").addEventListener("click", function () { showView("verify"); });
    $("btn-library").addEventListener("click", function () {
      var open = $("library").classList.toggle("is-open");
      $("btn-library").setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("mouseover", function (event) { var chip = event.target.closest && event.target.closest("[data-cite]"); if (chip) setLinked(chip.getAttribute("data-cite"), true); });
    document.addEventListener("mouseout", function (event) { var chip = event.target.closest && event.target.closest("[data-cite]"); if (chip) setLinked(chip.getAttribute("data-cite"), false); });
    document.addEventListener("focusin", function (event) { var chip = event.target.closest && event.target.closest("[data-cite]"); if (chip) setLinked(chip.getAttribute("data-cite"), true); });
    document.addEventListener("focusout", function (event) { var chip = event.target.closest && event.target.closest("[data-cite]"); if (chip) setLinked(chip.getAttribute("data-cite"), false); });
    document.addEventListener("click", function (event) { var chip = event.target.closest && event.target.closest("button[data-cite]"); if (chip) jumpTo(chip.getAttribute("data-cite")); });
    $("question").value = scenario.question;
    LANES.forEach(function (lane) { nodes[lane].prompt.value = scenario.defaults[lane].prompt; });
    return refreshStatus();
  }

  api("GET", "/scenario.json").then(init).catch(function (error) {
    $("main").textContent = "The app could not start: " + error.message;
  });
})();
