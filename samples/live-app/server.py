"""The live Microsoft IQ app: ask one business question and watch the four IQs answer for real.

A small local web server. The page asks Work IQ, Fabric IQ, Foundry IQ and Web IQ in parallel, shows what each one returned
with its sources, and has the model deployed in your Foundry project write one cited answer from that evidence. A second
view runs the same live checks as ``live-demo.ps1 -Action Test``.

The server holds your identity (the Azure Developer CLI sign-in, the Work IQ sign-in and the Web IQ key), so it listens on this
machine only, refuses requests that do not come from its own page, and never sends a key or a token to the browser.

Run it through ``live-demo.ps1 -Action App``, or directly inside the sample's Python environment:
    python server.py --env-file <the sample's .env> [--port 8787] [--open]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIVE = ROOT / "scripts" / "live"
ICONS = ROOT / "docs" / "assets" / "icons"
if str(LIVE) not in sys.path:
    sys.path.insert(0, str(LIVE))

import iq_common as common  # noqa: E402
import iq_lanes as lanes  # noqa: E402
import workiq_auth  # noqa: E402

STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
}
ICON_NAME = re.compile(r"^/icons/([a-z0-9-]+\.svg)$")
VERIFY_AREAS = ("work", "web", "foundry", "fabric")
MAX_BODY = 256 * 1024
LOOPBACK = {"127.0.0.1", "localhost", "::1"}
EVIDENCE_FIELDS = ("id", "title", "snippet", "text", "source", "url", "when")
RESULT_FIELDS = ("lane", "name", "status", "message", "seconds", "answer", "link")


def load_scenario(path: Path) -> dict:
    scenario = json.loads(Path(path).read_text(encoding="utf-8"))
    for lane in lanes.LANES:
        if not scenario.get("defaults", {}).get(lane, {}).get("prompt"):
            raise ValueError(f"scenario.json needs defaults.{lane}.prompt")
    if not scenario.get("question") or not scenario.get("prompts"):
        raise ValueError("scenario.json needs a question and a list of prompts")
    return scenario


def result_from_json(data: dict) -> lanes.LaneResult:
    """Rebuild a lane result the browser sends back for the answer step, keeping only the fields the answer uses."""
    evidence = [lanes.Evidence(**{key: str(item.get(key, ""))[:4000] for key in EVIDENCE_FIELDS})
                for item in (data.get("evidence") or [])[:20] if isinstance(item, dict) and item.get("id")]
    values = {key: data.get(key, "") for key in RESULT_FIELDS if key != "seconds"}
    return lanes.LaneResult(**{key: str(value) for key, value in values.items()}, seconds=0.0, evidence=evidence)


class VerifyJobs:
    """Runs the live smoke test for one area in a child process, so the page shows exactly what the command line shows."""

    def __init__(self, env_file: Path, *, python: str | None = None, smoke: Path = LIVE / "smoke_test.py",
                 runner: Callable[..., Any] = subprocess.run) -> None:
        self.env_file, self.python, self.smoke, self.runner = Path(env_file), python or sys.executable, smoke, runner
        self.jobs: dict[str, dict] = {}
        self.lock = threading.Lock()

    def start(self, area: str) -> str:
        with self.lock:
            for job_id, job in self.jobs.items():
                if job["area"] == area and job["state"] == "running":
                    return job_id
            job_id = secrets.token_hex(6)
            self.jobs[job_id] = {"area": area, "state": "running", "results": [], "message": ""}
        threading.Thread(target=self._run, args=(job_id, area), name=f"verify-{area}", daemon=True).start()
        return job_id

    def get(self, job_id: str) -> dict | None:
        with self.lock:
            job = self.jobs.get(job_id)
            return dict(job) if job else None

    def _run(self, job_id: str, area: str) -> None:
        out = Path(tempfile.gettempdir()) / f"iq-live-app-{job_id}.json"
        results: list = []
        message = ""
        try:
            process = self.runner([self.python, str(self.smoke), "--env-file", str(self.env_file), "--only", area, "--json-out", str(out)],
                                  capture_output=True, text=True, timeout=1500)
            if out.exists():
                results = json.loads(out.read_text(encoding="utf-8"))
            else:
                message = (process.stderr or process.stdout or "the test produced no results")[-400:]
        except Exception as error:  # noqa: BLE001
            message = f"{type(error).__name__}: {str(error)[:300]}"
        finally:
            out.unlink(missing_ok=True)
        with self.lock:
            self.jobs[job_id].update(state="done", results=results, message=message)


class LiveApp:
    """The app's behaviour, independent of HTTP: what is ready, running one lane, planning, answering and verifying."""

    def __init__(self, scenario: dict, sign_in: workiq_auth.WorkIqSignIn, env_file: Path, *, jobs: VerifyJobs | None = None,
                 lane_runner: Callable[..., Any] | None = None, planner: Callable[..., Any] | None = None,
                 answerer: Callable[..., Any] | None = None) -> None:
        self.scenario, self.sign_in, self.env_file = scenario, sign_in, Path(env_file)
        self.jobs = jobs or VerifyJobs(self.env_file)
        self.lane_runner = lane_runner or lanes.run_lane
        self.planner = planner or lanes.plan_question
        self.answerer = answerer or lanes.synthesize

    def lane_options(self, lane: str, prompt_id: str) -> dict:
        prompt = next((item for item in self.scenario["prompts"] if item["id"] == prompt_id), {})
        merged = dict(self.scenario["defaults"][lane].get("options", {}))
        merged.update(((prompt.get("lanes") or {}).get(lane) or {}).get("options", {}))
        return merged

    def status(self) -> dict:
        setting = common.setting
        sign_in = self.sign_in.status()
        if not sign_in["configured"]:
            work = {"state": "notConfigured", "detail": "The Work IQ app is not set up. Run live-demo.ps1 -Action WorkIqSetup."}
        elif sign_in["signedIn"]:
            work = {"state": "ready", "detail": f"Signed in as {sign_in['account']}."}
        else:
            work = {"state": "signInRequired", "detail": "Work IQ answers as you. Sign in once to use it."}
        ontology, agent = bool(setting("FABRIC_ONTOLOGY_MCP_URL")), bool(setting("FABRIC_DATA_AGENT_MCP_URL"))
        fabric = ({"state": "ready", "detail": "Ontology" + (" and data agent" if agent else "") + " endpoints found."}
                  if ontology or agent else {"state": "notConfigured", "detail": "No ontology or data agent endpoint. See the live deployment guide."})
        foundry = ({"state": "ready", "detail": "Azure AI Search knowledge base endpoint found."} if setting("AZURE_AI_SEARCH_SERVICE_ENDPOINT")
                   else {"state": "notConfigured", "detail": "No Azure AI Search endpoint. Deploy first."})
        web = ({"state": "ready", "detail": "Web IQ key found."} if setting("WEB_IQ_KEY")
               else {"state": "notConfigured", "detail": "No Web IQ key. Set WEB_IQ_KEY; see the live deployment guide."})
        model_ready = bool(setting("AZURE_OPENAI_ENDPOINT") and setting("AZURE_OPENAI_CHATGPT_DEPLOYMENT"))
        model = {"state": "ready" if model_ready else "notConfigured", "name": setting("AZURE_OPENAI_CHATGPT_MODEL_NAME"),
                 "detail": "Writes the plan and the answer." if model_ready else "No model deployment. Deploy first."}
        return {"lanes": {"work": work, "fabric": fabric, "foundry": foundry, "web": web}, "model": model,
                "signIn": {"pending": sign_in["pending"], "error": sign_in["error"], "account": sign_in["account"]}}

    def run_lane(self, lane: str, prompt: str, prompt_id: str) -> dict:
        options = self.lane_options(lane, prompt_id)
        result = asyncio.run(self.lane_runner(lane, prompt, options, token_provider=self.sign_in.token))
        return result.as_dict()

    def plan(self, question: str, wanted: list[str]) -> dict:
        return {"plan": asyncio.run(self.planner(question, wanted))}

    def answer(self, question: str, results: list[dict]) -> dict:
        return asyncio.run(self.answerer(question, [result_from_json(item) for item in results]))


def make_handler(app: LiveApp, host_ports: Callable[[], set[str]]):
    class Handler(BaseHTTPRequestHandler):
        server_version = "IQLiveApp"
        sys_version = ""

        def log_message(self, format, *args):  # noqa: A002 - signature set by the base class
            sys.stderr.write("%s %s\n" % (self.address_string(), format % args))

        def send_json(self, status: int, payload: Any) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def send_file(self, path: Path, content_type: str) -> None:
            body = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; "
                                                        "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(body)

        def allowed(self, post: bool) -> bool:
            """Only this machine's own page may call the server: the Host must be ours (no DNS rebinding) and a POST must come from the
            page itself (a custom header a browser will not add to a cross-site request, and a matching Origin when one is sent)."""
            host = self.headers.get("Host", "")
            if host not in host_ports():
                return self.refuse("This server answers only on its own local address.", post)
            if post:
                origin = self.headers.get("Origin")
                if self.headers.get("X-IQ-App") != "live" or (origin and urlparse(origin).netloc != host):
                    return self.refuse("Requests must come from the app's own page.", post)
            return True

        def refuse(self, message: str, post: bool) -> bool:
            """Answer 403. A refused POST's body is read and dropped first: replying and closing with unread data can reset the connection
            on Windows, so the caller would see a network error instead of the refusal."""
            if post:
                self.drain(self.body_length())
            self.send_json(HTTPStatus.FORBIDDEN, {"error": message})
            return False

        def body_length(self) -> int:
            try:
                return int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return -1

        def drain(self, length: int) -> None:
            """Read and drop a refused body, so the client sees the answer rather than a reset connection."""
            remaining = length if 0 < length <= 8 * MAX_BODY else 0
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)

        def read_json(self) -> dict | None:
            length = self.body_length()
            if length < 0 or length > MAX_BODY:
                self.drain(length)
                self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "The request body is too large."})
                return None
            try:
                data = json.loads(self.rfile.read(length) or b"{}")
            except ValueError:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "The request body is not JSON."})
                return None
            if not isinstance(data, dict):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "The request body must be a JSON object."})
                return None
            return data

        def do_GET(self) -> None:  # noqa: N802
            if not self.allowed(post=False):
                return
            path = urlparse(self.path).path
            if path == "/api/status":
                return self.send_json(HTTPStatus.OK, app.status())
            if path == "/scenario.json":
                return self.send_json(HTTPStatus.OK, app.scenario)
            job = re.fullmatch(r"/api/verify/([0-9a-f]{12})", path)
            if job:
                found = app.jobs.get(job.group(1))
                return self.send_json(HTTPStatus.OK if found else HTTPStatus.NOT_FOUND, found or {"error": "No such test run."})
            if path in STATIC:
                name, content_type = STATIC[path]
                return self.send_file(HERE / name, content_type)
            icon = ICON_NAME.match(path)
            if icon and (ICONS / icon.group(1)).is_file():
                return self.send_file(ICONS / icon.group(1), "image/svg+xml")
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

        def do_POST(self) -> None:  # noqa: N802
            if not self.allowed(post=True):
                return
            data = self.read_json()
            if data is None:
                return
            path = urlparse(self.path).path
            try:
                if path == "/api/lane":
                    lane, prompt = data.get("lane"), data.get("prompt")
                    if lane not in lanes.LANES or not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 2000:
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "A lane and a prompt of up to 2000 characters are required."})
                    return self.send_json(HTTPStatus.OK, app.run_lane(lane, prompt.strip(), str(data.get("promptId", ""))))
                if path == "/api/plan":
                    question, wanted = data.get("question"), data.get("lanes")
                    if (not isinstance(question, str) or not 0 < len(question.strip()) <= 2000 or not isinstance(wanted, list)
                            or not wanted or any(lane not in lanes.LANES for lane in wanted)):
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "A question and a list of lanes are required."})
                    return self.send_json(HTTPStatus.OK, app.plan(question.strip(), wanted))
                if path == "/api/answer":
                    question, results = data.get("question"), data.get("results")
                    if (not isinstance(question, str) or not 0 < len(question.strip()) <= 2000 or not isinstance(results, list)
                            or not 0 < len(results) <= 4 or not all(isinstance(item, dict) for item in results)):
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "A question and up to four lane results are required."})
                    return self.send_json(HTTPStatus.OK, app.answer(question.strip(), results))
                if path == "/api/signin":
                    method = data.get("method", "browser")
                    if method not in ("browser", "device"):
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "The method must be browser or device."})
                    try:
                        return self.send_json(HTTPStatus.OK, {"pending": app.sign_in.begin(device_code=method == "device")})
                    except (lanes.SignInRequired, lanes.SetupRequired) as error:
                        return self.send_json(HTTPStatus.CONFLICT, {"error": str(error)})
                if path == "/api/verify":
                    if data.get("area") not in VERIFY_AREAS:
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": f"The area must be one of {', '.join(VERIFY_AREAS)}."})
                    return self.send_json(HTTPStatus.OK, {"id": app.jobs.start(data["area"])})
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception as error:  # noqa: BLE001 - one failed request must not stop the server
                return self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(error).__name__}: {str(error)[:240]}"})
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

    return Handler


class LocalServer(ThreadingHTTPServer):
    """On Windows, address reuse lets a second server bind the same port and take over this one's connections (and its
    callers' sign-ins), so there the port is bound exclusively; elsewhere reuse only speeds up a restart and is harmless."""

    allow_reuse_address = sys.platform != "win32"

    def server_bind(self) -> None:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def serve(app: LiveApp, host: str, port: int) -> ThreadingHTTPServer:
    if host not in LOOPBACK:
        raise ValueError("The app holds your sign-ins, so it listens on this machine only (127.0.0.1 or localhost).")
    allowed: set[str] = set()
    server = LocalServer((host, port), make_handler(app, lambda: allowed))
    bound = server.server_address[1]
    allowed.update({f"127.0.0.1:{bound}", f"localhost:{bound}", f"[::1]:{bound}"})  # the only Host headers this server answers to
    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The live Microsoft IQ app: one question, four IQs, answered by your own deployment.")
    parser.add_argument("--env-file", required=True, help="The .env file the sample generated during provisioning.")
    parser.add_argument("--port", type=int, default=8787, help="Local port; 0 picks a free one.")
    parser.add_argument("--host", default="127.0.0.1", help="Local address. Only loopback addresses are accepted.")
    parser.add_argument("--scenario", default=str(HERE / "scenario.json"), help="The story: prompts and per-IQ options.")
    parser.add_argument("--open", action="store_true", help="Open the page in the default browser.")
    args = parser.parse_args(argv)

    common.load_settings(Path(args.env_file))
    app = LiveApp(load_scenario(Path(args.scenario)), workiq_auth.from_settings(), Path(args.env_file))
    try:
        server = serve(app, args.host, args.port)
    except OSError as error:
        print(f"Cannot listen on port {args.port}: {error}. Stop the other copy of the app, or pass --port with a free port (0 picks one).", file=sys.stderr)
        return 1
    url = f"http://localhost:{server.server_address[1]}/"
    print(f"Microsoft IQ live app: {url}  (Ctrl+C to stop)", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
