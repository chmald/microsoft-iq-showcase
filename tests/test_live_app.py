"""The live app server: what it answers, what it refuses, and that it stays a local, domain-neutral shell around scenario.json."""
import importlib.util
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "samples" / "live-app"
LIVE = ROOT / "scripts" / "live"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "retarget-live-scenario.json"
SECRET_KEY = "key-0123456789-not-a-real-key"

if str(LIVE) not in sys.path:
    sys.path.insert(0, str(LIVE))
import iq_common as common  # noqa: E402
import iq_lanes as lanes  # noqa: E402

_spec = importlib.util.spec_from_file_location("live_app_server", APP / "server.py")
server = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = server
_spec.loader.exec_module(server)


class FakeSignIn:
    def __init__(self, configured=True, account="", pending=None, error=""):
        self.configured, self.account, self.pending, self.error, self.begun = configured, account, pending, error, []

    def status(self):
        return {"configured": self.configured, "signedIn": bool(self.account), "account": self.account, "pending": self.pending, "error": self.error}

    def token(self):
        return "token"

    def begin(self, *, device_code=False):
        if not self.configured:
            raise lanes.SetupRequired("create the app first")
        self.begun.append(device_code)
        return {"method": "device" if device_code else "browser"}


def start(tmp_path, scenario_path=APP / "scenario.json", *, sign_in=None, runner=None):
    ran = {"lanes": [], "plans": [], "answers": [], "commands": []}

    async def lane_runner(lane, prompt, options, *, token_provider):
        ran["lanes"].append((lane, prompt, options, token_provider()))
        return lanes.LaneResult(lane, lanes.NAMES[lane], status=lanes.OK, seconds=1.2, message="done",
                                evidence=[lanes.Evidence(f"{lanes.PREFIX[lane]}1", "title", "snippet", "text")])

    async def planner(question, wanted):
        ran["plans"].append((question, wanted))
        return {lane: f"sub-question for {lane}" for lane in wanted}

    async def answerer(question, results):
        ran["answers"].append((question, results))
        return {"ok": True, "answer": {"summary": "S", "points": [], "actions": [], "gaps": []}, "seconds": 0.1, "message": ""}

    def default_runner(command, **kwargs):
        ran["commands"].append(command)
        out = Path(command[command.index("--json-out") + 1])
        out.write_text(json.dumps([{"id": "WORK-1", "area": "Work IQ", "name": "check", "status": "PASS", "detail": "found it", "seconds": 0.5, "excerpt": ""}]), encoding="utf-8")
        return SimpleNamespace(stdout="", stderr="", returncode=0)

    env_file = tmp_path / ".env"
    jobs = server.VerifyJobs(env_file, python="python-under-test", runner=runner or default_runner)
    app = server.LiveApp(server.load_scenario(scenario_path), sign_in or FakeSignIn(), env_file, jobs=jobs,
                         lane_runner=lane_runner, planner=planner, answerer=answerer)
    httpd = server.serve(app, "127.0.0.1", 0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    port = httpd.server_address[1]
    return SimpleNamespace(base=f"http://127.0.0.1:{port}", port=port, app=app, httpd=httpd, ran=ran, sign_in=app.sign_in)


@pytest.fixture
def live(tmp_path):
    instance = start(tmp_path)
    yield instance
    instance.httpd.shutdown()
    instance.httpd.server_close()


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    values = {}
    monkeypatch.setattr(common, "setting", lambda name, default="": values.get(name, default))
    return values


def call(live, method, path, body=None, headers=None, raw=None):
    request_headers, data = {}, None
    if method == "POST":
        request_headers = {"Content-Type": "application/json", "X-IQ-App": "live"}
        data = raw if raw is not None else json.dumps(body if body is not None else {}).encode("utf-8")
    request_headers.update(headers or {})
    request = urllib.request.Request(live.base + path, data=data, method=method, headers=request_headers)
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read()


def post_json(live, path, body, **kwargs):
    status, headers, payload = call(live, "POST", path, body, **kwargs)
    return status, json.loads(payload)


def get_json(live, path, **kwargs):
    status, headers, payload = call(live, "GET", path, **kwargs)
    return status, json.loads(payload)


# --- status and static files --------------------------------------------------------------------------------------

def test_status_shows_what_is_ready_from_the_settings_alone_and_never_returns_a_secret(live, settings):
    settings.update({"WEB_IQ_KEY": SECRET_KEY, "FABRIC_ONTOLOGY_MCP_URL": "https://fabric.example/o", "AZURE_AI_SEARCH_SERVICE_ENDPOINT": "https://search.example",
                     "AZURE_OPENAI_ENDPOINT": "https://model.example", "AZURE_OPENAI_CHATGPT_DEPLOYMENT": "d", "AZURE_OPENAI_CHATGPT_MODEL_NAME": "model-x"})
    status, body = get_json(live, "/api/status")
    assert status == 200
    assert {lane: info["state"] for lane, info in body["lanes"].items()} == {"work": "signInRequired", "fabric": "ready", "foundry": "ready", "web": "ready"}
    assert body["model"] == {"state": "ready", "name": "model-x", "detail": "Writes the plan and the answer."}
    assert SECRET_KEY not in json.dumps(body)
    settings.clear()
    _, empty = get_json(live, "/api/status")
    assert {lane: info["state"] for lane, info in empty["lanes"].items()} == {"work": "signInRequired", "fabric": "notConfigured", "foundry": "notConfigured", "web": "notConfigured"}
    assert empty["model"]["state"] == "notConfigured"


def test_status_tells_a_missing_work_iq_app_from_a_missing_sign_in_and_shows_who_is_signed_in(tmp_path):
    for sign_in, state, text in [(FakeSignIn(configured=False), "notConfigured", "WorkIqSetup"), (FakeSignIn(account="presenter@example.test"), "ready", "presenter@example.test")]:
        instance = start(tmp_path, sign_in=sign_in)
        try:
            _, body = get_json(instance, "/api/status")
            assert body["lanes"]["work"]["state"] == state and text in body["lanes"]["work"]["detail"]
        finally:
            instance.httpd.shutdown()
            instance.httpd.server_close()


def test_the_page_its_assets_and_the_loaded_scenario_are_served(live):
    for path, kind in [("/", "text/html"), ("/index.html", "text/html"), ("/app.js", "text/javascript"), ("/styles.css", "text/css")]:
        status, headers, body = call(live, "GET", path)
        assert status == 200 and headers["Content-Type"].startswith(kind) and body, path
        assert "default-src 'self'" in headers["Content-Security-Policy"] and headers["Cache-Control"] == "no-store"
    _, scenario = get_json(live, "/scenario.json")
    assert scenario == json.loads((APP / "scenario.json").read_text(encoding="utf-8"))
    status, headers, body = call(live, "GET", "/icons/fabric.svg")
    assert status == 200 and headers["Content-Type"] == "image/svg+xml" and b"<svg" in body


def test_only_plain_icon_names_and_the_listed_files_are_served(live):
    for path in ("/server.py", "/scenario.json.bak", "/../server.py", "/icons/..%2Fserver.py", "/icons/%2e%2e/server.py", "/icons/nope.svg", "/icons/fabric.svg.txt", "/api/unknown"):
        assert call(live, "GET", path)[0] == 404, path


# --- refusals -----------------------------------------------------------------------------------------------------

def test_requests_from_another_host_or_another_page_are_refused(live):
    assert call(live, "GET", "/api/status", headers={"Host": "attacker.example"})[0] == 403
    assert call(live, "POST", "/api/plan", {"question": "q", "lanes": ["work"]}, headers={"Host": "attacker.example"})[0] == 403
    assert call(live, "POST", "/api/plan", {"question": "q", "lanes": ["work"]}, headers={"X-IQ-App": ""})[0] == 403
    assert call(live, "POST", "/api/plan", {"question": "q", "lanes": ["work"]}, headers={"Origin": "https://attacker.example"})[0] == 403
    assert live.ran["plans"] == []
    assert post_json(live, "/api/plan", {"question": "q", "lanes": ["work"]}, headers={"Origin": live.base})[0] == 200
    assert live.ran["plans"] == [("q", ["work"])]


def test_a_refused_post_is_answered_only_after_its_body_has_been_read(live):
    # Answering a refused POST while its body is unread can reset the connection on Windows, so the caller never sees the 403.
    body = json.dumps({"question": "q", "lanes": ["work"]}).encode("utf-8")
    head = (b"POST /api/plan HTTP/1.1\r\nHost: attacker.example\r\nContent-Type: application/json\r\nX-IQ-App: live\r\n"
            b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n\r\n")
    with socket.create_connection(("127.0.0.1", live.port), timeout=5) as connection:
        connection.sendall(head)
        connection.settimeout(0.4)
        with pytest.raises(socket.timeout):
            connection.recv(1)
        connection.settimeout(5)
        connection.sendall(body)
        status_line = connection.recv(4096).split(b"\r\n", 1)[0]
    assert b" 403 " in status_line and live.ran["plans"] == []


def test_malformed_oversized_and_invalid_requests_are_rejected_with_a_reason(live):
    assert call(live, "POST", "/api/lane", raw=b"{not json")[0] == 400
    assert call(live, "POST", "/api/lane", raw=b"[1]")[0] == 400
    assert call(live, "POST", "/api/lane", raw=b" " * (server.MAX_BODY + 1))[0] == 413
    for body in ({"lane": "nope", "prompt": "q"}, {"lane": "work", "prompt": ""}, {"lane": "work", "prompt": "x" * 2001}, {"lane": "work"}):
        status, reply = post_json(live, "/api/lane", body)
        assert status == 400 and "required" in reply["error"], body
    for body in ({"question": "", "lanes": ["work"]}, {"question": "q", "lanes": []}, {"question": "q", "lanes": ["nope"]}, {"question": "q"}):
        assert post_json(live, "/api/plan", body)[0] == 400, body
    for body in ({"question": "q", "results": []}, {"question": "q", "results": [{}] * 5}, {"question": "q", "results": ["x"]}, {"results": [{}]}):
        assert post_json(live, "/api/answer", body)[0] == 400, body
    assert post_json(live, "/api/signin", {"method": "carrier-pigeon"})[0] == 400
    assert post_json(live, "/api/verify", {"area": "everything"})[0] == 400
    assert post_json(live, "/api/nothing", {})[0] == 404
    assert live.ran["lanes"] == [] and live.ran["answers"] == []


# --- the steps ----------------------------------------------------------------------------------------------------

def test_a_lane_runs_with_the_options_the_scenario_gives_that_prompt_and_the_users_token(live):
    status, result = post_json(live, "/api/lane", {"lane": "fabric", "prompt": "revenue?", "promptId": "fabric-revenue"})
    assert status == 200 and result["status"] == "ok" and result["evidence"][0]["id"] == "F1" and result["seconds"] == 1.2
    lane, prompt, options, token = live.ran["lanes"][0]
    assert (lane, prompt, token) == ("fabric", "revenue?", "token")
    assert options == {"mode": "agent", "tool": "ask_ontology", "argument": "request"}
    post_json(live, "/api/lane", {"lane": "fabric", "prompt": "free text"})
    assert live.ran["lanes"][1][2] == {"mode": "ontology", "tool": "ask_ontology", "argument": "request"}
    post_json(live, "/api/lane", {"lane": "web", "prompt": "docs", "promptId": "web-docs"})
    assert live.ran["lanes"][2][2] == {"path": "/search/web", "maxResults": 5}


def test_the_model_plans_and_answers_from_the_results_the_page_sends_back(live):
    assert post_json(live, "/api/plan", {"question": "q", "lanes": ["work", "web"]}) == (200, {"plan": {"work": "sub-question for work", "web": "sub-question for web"}})
    evidence = [{"id": f"K{i}", "title": "t", "snippet": "s", "text": "x" * 5000, "source": "kb", "url": "", "when": "", "extra": "dropped"} for i in range(25)]
    results = [{"lane": "foundry", "name": "Foundry IQ", "status": "ok", "message": "m", "seconds": 9, "answer": "", "link": "", "evidence": evidence, "ignored": 1}]
    status, reply = post_json(live, "/api/answer", {"question": "the question", "results": results})
    assert status == 200 and reply["ok"] is True
    question, rebuilt = live.ran["answers"][0]
    assert question == "the question" and rebuilt[0].lane == "foundry" and rebuilt[0].status == "ok"
    assert len(rebuilt[0].evidence) == 20 and len(rebuilt[0].evidence[0].text) == 4000 and not hasattr(rebuilt[0].evidence[0], "extra")


def test_signing_in_starts_in_the_chosen_way_and_a_missing_app_is_reported(tmp_path):
    instance = start(tmp_path, sign_in=FakeSignIn())
    try:
        assert post_json(instance, "/api/signin", {}) == (200, {"pending": {"method": "browser"}})
        assert post_json(instance, "/api/signin", {"method": "device"}) == (200, {"pending": {"method": "device"}})
        assert instance.sign_in.begun == [False, True]
    finally:
        instance.httpd.shutdown()
        instance.httpd.server_close()
    missing = start(tmp_path, sign_in=FakeSignIn(configured=False))
    try:
        status, reply = post_json(missing, "/api/signin", {})
        assert status == 409 and "create the app first" in reply["error"]
    finally:
        missing.httpd.shutdown()
        missing.httpd.server_close()


def finished(live, job_id):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        _, job = get_json(live, f"/api/verify/{job_id}")
        if job["state"] == "done":
            return job
        time.sleep(0.02)
    raise AssertionError("the test run never finished")


def test_verify_runs_the_smoke_test_in_a_child_process_and_returns_its_rows(live, tmp_path):
    status, started = post_json(live, "/api/verify", {"area": "work"})
    assert status == 200 and re.fullmatch(r"[0-9a-f]{12}", started["id"])
    job = finished(live, started["id"])
    assert job["results"][0]["id"] == "WORK-1" and job["results"][0]["status"] == "PASS" and job["message"] == ""
    command = live.ran["commands"][0]
    assert command[0] == "python-under-test" and command[1].endswith("smoke_test.py")
    assert command[command.index("--only") + 1] == "work" and command[command.index("--env-file") + 1] == str(tmp_path / ".env")
    assert get_json(live, "/api/verify/0123456789ab")[0] == 404
    assert call(live, "GET", "/api/verify/not-an-id")[0] == 404


def test_a_test_run_that_produces_nothing_reports_why(tmp_path):
    def crashed(command, **kwargs):
        return SimpleNamespace(stdout="", stderr="Traceback: no module named mcp", returncode=1)

    instance = start(tmp_path, runner=crashed)
    try:
        _, started = post_json(instance, "/api/verify", {"area": "web"})
        job = finished(instance, started["id"])
        assert job["results"] == [] and "no module named mcp" in job["message"]
    finally:
        instance.httpd.shutdown()
        instance.httpd.server_close()


# --- the server's own boundaries ----------------------------------------------------------------------------------

def test_the_server_listens_on_this_machine_only_and_a_second_copy_cannot_share_its_port(live):
    with pytest.raises(ValueError):
        server.serve(live.app, "0.0.0.0", 0)
    with pytest.raises(OSError):
        server.serve(live.app, "127.0.0.1", live.port)


def test_a_failing_step_answers_with_an_error_and_the_server_keeps_running(tmp_path):
    instance = start(tmp_path)

    async def explode(lane, prompt, options, *, token_provider):
        raise RuntimeError("the lane blew up")

    instance.app.lane_runner = explode
    try:
        status, reply = post_json(instance, "/api/lane", {"lane": "web", "prompt": "q"})
        assert status == 500 and "the lane blew up" in reply["error"]
        assert get_json(instance, "/api/status")[0] == 200
    finally:
        instance.httpd.shutdown()
        instance.httpd.server_close()


# --- the shell stays domain-neutral and safe ----------------------------------------------------------------------

def has_word(term, text):
    """Whole-word match; a hyphenated compound such as the HTTP value no-store is one word, not the example domain's 'store'."""
    return re.search(rf"(?<![\w-]){re.escape(term)}(?![\w-])", text, re.IGNORECASE) is not None


SHARED = [APP / "index.html", APP / "app.js", APP / "styles.css", APP / "server.py", LIVE / "iq_lanes.py", LIVE / "iq_common.py", LIVE / "workiq_auth.py"]


def test_the_shared_files_hold_no_example_domain_words():
    terms = json.loads((APP / "scenario.json").read_text(encoding="utf-8"))["guard"]["domainTerms"]
    assert len(terms) >= 12 and all(term == term.lower() for term in terms)
    for path in SHARED:
        hits = [term for term in terms if has_word(term, path.read_text(encoding="utf-8"))]
        assert not hits, f"{path.name} contains example-domain words: {hits}"


def test_the_scenario_is_complete_and_refers_only_to_known_lanes_and_icons():
    scenario = json.loads((APP / "scenario.json").read_text(encoding="utf-8"))
    assert set(scenario["defaults"]) == set(lanes.LANES) and all(entry["prompt"] for entry in scenario["defaults"].values())
    ids = [prompt["id"] for prompt in scenario["prompts"]]
    assert len(ids) == len(set(ids)) and "story" in ids
    for prompt in scenario["prompts"]:
        assert prompt["lanes"] and set(prompt["lanes"]) <= set(lanes.LANES), prompt["id"]
        assert all(entry["prompt"].strip() for entry in prompt["lanes"].values()), prompt["id"]
        assert {"group", "title", "note", "question"} <= set(prompt), prompt["id"]
    story = next(prompt for prompt in scenario["prompts"] if prompt["id"] == "story")
    assert set(story["lanes"]) == set(lanes.LANES) and story["question"] == scenario["question"]
    script = (APP / "app.js").read_text(encoding="utf-8")
    for icon in re.findall(r'icon: "([a-z0-9-]+\.svg)"', script):
        assert (ROOT / "docs" / "assets" / "icons" / icon).is_file(), icon


def test_a_scenario_that_lacks_a_lane_or_a_question_is_refused(tmp_path):
    scenario = json.loads((APP / "scenario.json").read_text(encoding="utf-8"))
    broken = {**scenario, "defaults": {key: value for key, value in scenario["defaults"].items() if key != "web"}}
    (tmp_path / "a.json").write_text(json.dumps(broken), encoding="utf-8")
    with pytest.raises(ValueError, match="defaults.web.prompt"):
        server.load_scenario(tmp_path / "a.json")
    (tmp_path / "b.json").write_text(json.dumps({**scenario, "prompts": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="question and a list of prompts"):
        server.load_scenario(tmp_path / "b.json")


def test_the_app_retargets_to_another_domain_through_the_scenario_file_alone(tmp_path):
    baseline_terms = json.loads((APP / "scenario.json").read_text(encoding="utf-8"))["guard"]["domainTerms"]
    instance = start(tmp_path, FIXTURE)
    try:
        _, scenario = get_json(instance, "/scenario.json")
        assert scenario["question"].startswith("Do the new hires starting Monday")
        served = "\n".join(call(instance, "GET", path)[2].decode("utf-8") for path in ("/", "/app.js", "/styles.css")) + json.dumps(scenario)
        assert [term for term in baseline_terms if has_word(term, served)] == []
        assert sum(1 for term in scenario["guard"]["domainTerms"] if has_word(term, served)) >= 3
        post_json(instance, "/api/lane", {"lane": "foundry", "prompt": "who approves?", "promptId": "onboarding"})
        assert instance.ran["lanes"][0][2] == {"knowledgeBase": "people-policies-kb"}
    finally:
        instance.httpd.shutdown()
        instance.httpd.server_close()


def test_the_page_script_never_turns_service_text_into_markup():
    script = (APP / "app.js").read_text(encoding="utf-8")
    for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function", "setAttribute(\"style\""):
        assert forbidden not in script, forbidden
    assert script.count("target: \"_blank\"") == script.count("rel: \"noopener noreferrer\"") >= 3
    assert "style=" not in (APP / "index.html").read_text(encoding="utf-8")
