#!/usr/bin/env python3
"""Quick-login gateway: forwards to the CISO Assistant frontend and fills the login form."""
import http.client, json, os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
UP_HOST, UP_PORT = "127.0.0.1", int(os.environ.get("UPSTREAM_PORT", "8080"))
PORT = int(os.environ.get("LOGIN_PORT", "8090"))
HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-authorization", "proxy-authenticate"}


def upstream_origin():
    try:
        for line in open(os.path.join(LAB, ".env"), encoding="utf-8"):
            if line.startswith("CA_URL="):
                return line.split("=", 1)[1].strip().rstrip("/")
    except OSError:
        pass
    name = os.environ.get("CODESPACE_NAME")
    if name:
        return "https://%s-%d.%s" % (name, UP_PORT, os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev"))
    return "http://localhost:%d" % UP_PORT


def creds():
    out = {}
    try:
        for line in open(os.path.join(LAB, "admin-credentials.txt"), encoding="utf-8"):
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip().lower()] = v.strip()
    except OSError:
        pass
    return out


SCRIPT = """<script>(function(){var C=%s;if(!C.email)return;
function setv(el,v){var d=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value');d.set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));}
var t=setInterval(function(){var p=document.querySelector('input[type=password]');var e=document.querySelector('input[type=email],input[name=username],input[name=email],input[name=login]');
if(!p||!e||p.offsetParent===null)return;clearInterval(t);setv(e,C.email);setv(p,C.password);
var last=0;try{last=+sessionStorage.getItem('qlogin')||0}catch(x){}
if(Date.now()-last>20000){try{sessionStorage.setItem('qlogin',String(Date.now()))}catch(x){}
setTimeout(function(){var f=p.form;var b=f&&f.querySelector('button[type=submit],button:not([type])');if(b)b.click();},400);}},250);})();</script>"""


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def handle_any(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else None
        uo = upstream_origin()
        host_up = urlparse(uo).netloc
        me_host = self.headers.get("Host", "")
        proto = self.headers.get("X-Forwarded-Proto") or ("https" if "app.github.dev" in me_host else "http")
        me = "%s://%s" % (proto, me_host)
        h = {}
        for k, v in self.headers.items():
            lk = k.lower()
            if lk in HOP or lk in ("host", "accept-encoding", "content-length"):
                continue
            if lk in ("origin", "referer"):
                v = v.replace(me, uo)
            h[k] = v
        h["Host"] = host_up
        h["Accept-Encoding"] = "identity"
        if body is not None:
            h["Content-Length"] = str(len(body))
        try:
            c = http.client.HTTPConnection(UP_HOST, UP_PORT, timeout=60)
            c.request(self.command, self.path, body=body, headers=h)
            r = c.getresponse()
            data = r.read()
        except Exception:
            self.send_response(502); self.send_header("Content-Length", "0"); self.end_headers(); return
        ctype = r.getheader("Content-Type", "")
        if "text/html" in ctype and data:
            txt = data.decode("utf-8", "replace").replace(uo, me)
            inj = SCRIPT % json.dumps(creds())
            txt = txt.replace("</body>", inj + "</body>", 1) if "</body>" in txt else txt + inj
            data = txt.encode("utf-8")
        self.send_response(r.status)
        for k, v in r.getheaders():
            lk = k.lower()
            if lk in HOP or lk in ("content-length", "content-encoding"):
                continue
            if lk == "location":
                v = v.replace(uo, me)
            if lk == "set-cookie":
                v = re.sub(r";\s*Domain=[^;]*", "", v, flags=re.I)
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = handle_any


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
