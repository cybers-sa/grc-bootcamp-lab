#!/usr/bin/env python3
"""GRC Bootcamp Lab dashboard: platform control, cases, answer checking."""
import json
import os
import re
import shutil
import subprocess
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

LAB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CASES = os.path.join(LAB, "cases")
HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8000"))
LOG = os.environ.get("GRC_START_LOG", "/tmp/grc-start.log")
ID_RE = re.compile(r"^grc-\d{2}$")

LOCK = threading.Lock()
STATE = {"proc": None, "busy": None}


# ---------------------------------------------------------------- cases
def case_ids():
    try:
        return sorted(d for d in os.listdir(CASES) if ID_RE.match(d) and os.path.isfile(os.path.join(CASES, d, "case.json")))
    except OSError:
        return []


def load_case(cid):
    with open(os.path.join(CASES, cid, "case.json"), encoding="utf-8") as f:
        return json.load(f)


def load_notes(cid):
    try:
        with open(os.path.join(CASES, cid, "notes.json"), encoding="utf-8") as f:
            n = json.load(f)
        return n if isinstance(n, dict) else {}
    except (OSError, ValueError):
        return {}


def save_notes(cid, notes):
    clean = {}
    for k, v in notes.items():
        if re.match(r"^[a-z0-9_]{1,40}$", str(k)) and isinstance(v, (str, int, float, bool)) and len(str(v)) < 20000:
            clean[str(k)] = v
    with open(os.path.join(CASES, cid, "notes.json"), "w", encoding="utf-8") as f:
        json.dump(clean, f, ensure_ascii=False)
    return clean


def public_case(cid):
    c = load_case(cid)
    notes = load_notes(cid)
    return {
        "id": cid, "title": c["title"], "level": c["level"], "minutes": c.get("minutes"),
        "ticket": c["ticket"], "intro": c.get("intro"), "tables": c.get("tables", []), "tasks": c.get("tasks", []),
        "qlist": [{"n": i + 1, "q": q["q"]} for i, q in enumerate(c["questions"])],
        "notes": notes, "progress": progress(c, notes),
    }


def progress(c, notes):
    total = len(c["questions"])
    return {"answered": sum(1 for i in range(total) if notes.get("ok%d" % (i + 1))), "total": total,
            "started": any(k.startswith(("q", "ok", "task", "summary")) and v for k, v in notes.items()),
            "reported": bool(str(notes.get("summary", "")).strip())}


def norm_text(t):
    t = re.sub(r"[ً-ْـ]", "", str(t).lower())
    return t.translate(str.maketrans("أإآىة", "ااايه")) + " "


def alt_in(alt, text):
    alt = norm_text(alt).strip()
    if not alt:
        return False
    if len(alt) <= 3:
        return re.search(r"(?<!\w)" + re.escape(alt) + r"(?!\w)", text) is not None
    return alt in text


def check_answer(cid, q, answer, attempt=1):
    c = load_case(cid)
    if not 1 <= q <= len(c["questions"]):
        return {"error": "bad question"}
    spec = c["questions"][q - 1]
    text = norm_text(answer)
    ok = all(any(alt_in(a, text) for a in g["any"]) for g in spec["groups"])
    hints = spec.get("hints") or []
    return {"correct": ok, "hint": None if ok or not hints else hints[min(max(attempt, 1), len(hints)) - 1]}


def build_draft(cid, answers):
    c = load_case(cid)
    for i in range(len(c["questions"])):
        if not check_answer(cid, i + 1, answers.get("q%d" % (i + 1), ""))["correct"]:
            return {"error": "Answer all questions correctly first"}
    return {"fields": c["report"]}


# ---------------------------------------------------------------- platform
def run(args, timeout=60):
    return subprocess.run(args, cwd=LAB, capture_output=True, text=True, timeout=timeout)


def platform_url():
    try:
        for line in open(os.path.join(LAB, ".env"), encoding="utf-8"):
            if line.startswith("CA_URL="):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    name = os.environ.get("CODESPACE_NAME")
    if name:
        return "https://%s-8080.%s" % (name, os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev"))
    return "http://localhost:8080"


def healthy():
    try:
        with urllib.request.urlopen("http://localhost:8080/api/health/", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def containers_running():
    try:
        r = run(["docker", "compose", "ps", "--format", "json"], timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    for line in r.stdout.splitlines():
        try:
            if json.loads(line).get("State") == "running":
                return True
        except ValueError:
            continue
    return False


def quick_url():
    u = platform_url()
    return u.replace("-8080.", "-8090.") if "-8080." in u else u.replace(":8080", ":8090")


def platform_status():
    if not shutil.which("docker"):
        return {"state": "unavailable", "url": quick_url()}
    with LOCK:
        proc, busy = STATE["proc"], STATE["busy"]
    if busy:
        state = busy
    elif healthy():
        state = "running"
    elif (proc is not None and proc.poll() is None) or containers_running():
        state = "starting"
    else:
        state = "stopped"
    return {"state": state, "url": quick_url()}


def start_platform():
    with LOCK:
        if STATE["busy"] or (STATE["proc"] is not None and STATE["proc"].poll() is None):
            return
        log = open(LOG, "w")
        STATE["proc"] = subprocess.Popen(["bash", os.path.join(LAB, "start.sh")], cwd=LAB, stdout=log, stderr=subprocess.STDOUT,
                                         stdin=subprocess.DEVNULL, start_new_session=True)


def stop_platform(then_start=False):
    def work():
        try:
            with LOCK:
                p = STATE["proc"]
            if p is not None and p.poll() is None:
                p.terminate()
            run(["docker", "compose", "stop"], timeout=180)
        except (OSError, subprocess.SubprocessError):
            pass
        finally:
            with LOCK:
                STATE["busy"] = None
            if then_start:
                start_platform()
    with LOCK:
        if STATE["busy"]:
            return
        STATE["busy"] = "stopping"
    threading.Thread(target=work, daemon=True).start()


def credentials():
    out = {}
    try:
        for line in open(os.path.join(LAB, "admin-credentials.txt"), encoding="utf-8"):
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip().lower()] = v.strip()
    except OSError:
        return None
    return out or None


def log_tail(n=25):
    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-n:])
    except OSError:
        return ""


# ---------------------------------------------------------------- http
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, ctype):
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            return self.send_json({"error": "not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self, limit=262144):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit:
            raise ValueError("too large")
        return json.loads(self.rfile.read(n) or b"{}")

    def cid(self, url):
        c = parse_qs(url.query).get("id", [""])[0]
        return c if ID_RE.match(c) and c in case_ids() else None

    def do_GET(self):
        url = urlparse(self.path)
        p = url.path
        if p in ("/", "/index.html"):
            return self.send_file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
        if p in ("/workday", "/arena"):
            return self.send_file(os.path.join(LAB, p[1:], "index.html"), "text/html; charset=utf-8")
        if p == "/logo.jpg":
            return self.send_file(os.path.join(HERE, "logo.jpg"), "image/jpeg")
        if p == "/api/cases":
            out = []
            for cid in reversed(case_ids()):
                c = load_case(cid)
                out.append({"id": cid, "title": c["title"], "level": c["level"], "minutes": c.get("minutes"), "new": bool(c.get("new")),
                            "progress": progress(c, load_notes(cid))})
            return self.send_json(out)
        if p == "/api/case":
            cid = self.cid(url)
            return self.send_json(public_case(cid) if cid else {"error": "not found"}, 200 if cid else 404)
        if p == "/api/platform":
            return self.send_json(platform_status())
        if p == "/api/platform/log":
            return self.send_json({"log": log_tail()})
        if p == "/api/platform/credentials":
            return self.send_json({"credentials": credentials()})
        return self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        url = urlparse(self.path)
        p = url.path
        try:
            body = self.read_json()
        except (ValueError, TypeError):
            return self.send_json({"error": "bad request"}, 400)
        if p in ("/api/platform/start", "/api/platform/stop", "/api/platform/restart"):
            if not shutil.which("docker"):
                return self.send_json({"error": "docker unavailable"}, 400)
            action = p.rsplit("/", 1)[1]
            if action == "start":
                start_platform()
            elif action == "stop":
                stop_platform()
            else:
                stop_platform(then_start=True)
            return self.send_json({"ok": True})
        cid = self.cid(url)
        if not cid:
            return self.send_json({"error": "not found"}, 404)
        if p == "/api/notes":
            return self.send_json({"notes": save_notes(cid, body.get("notes") or {})})
        if p == "/api/check":
            try:
                return self.send_json(check_answer(cid, int(body.get("q")), body.get("answer", ""), int(body.get("attempt", 1))))
            except (ValueError, TypeError):
                return self.send_json({"error": "bad request"}, 400)
        if p == "/api/draft":
            r = build_draft(cid, body.get("answers") or {})
            return self.send_json(r, 400 if "error" in r else 200)
        return self.send_json({"error": "not found"}, 404)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
