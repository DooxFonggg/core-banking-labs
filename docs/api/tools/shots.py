#!/usr/bin/env python3
"""Drive Chrome over CDP to screenshot the web-app, one entry per image.

    python3 docs/api/tools/shots.py 03

Reads `tools/scenarios/<chapter>.shots.json`:

    {"out": "03-clients", "hash": "#/clients", "waitFor": "mat-row",
     "click": "Tạo khách hàng", "fullPage": true}

Chrome is launched headless with `--ignore-certificate-errors` because the lab
serves a self-signed cert. No third-party package: the DevTools WebSocket is
spoken directly over a socket so the lab keeps needing only python3 + Chrome.
"""
import argparse
import base64
import json
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

TOOLS = pathlib.Path(__file__).resolve().parent
API_DIR = TOOLS.parent
IMAGES = API_DIR / "images" / "ui"

BASE_URL = "http://localhost:4200"
VIEWPORT = {"width": 1180, "height": 900}

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


class DevTools:
    """Minimal RFC 6455 client: enough for the DevTools protocol, nothing more."""

    def __init__(self, ws_url, timeout=60):
        _, _, host_port, path = ws_url.split("/", 3)
        host, port = host_port.rsplit(":", 1)
        self.sock = socket.create_connection((host, int(port)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(
            f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n".encode()
        )
        header = b""
        while b"\r\n\r\n" not in header:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("devtools closed during handshake")
            header += chunk
        if b"101" not in header.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"devtools handshake refused: {header[:200]!r}")
        self.buffer = b""
        self.next_id = 0

    def _send(self, payload, opcode=0x1):
        mask = os.urandom(4)
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", length)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", length)
        header += mask
        masked = bytes(byte ^ mask[i % 4] for i, byte in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_frame(self):
        while True:
            if len(self.buffer) >= 2:
                first, second = self.buffer[0], self.buffer[1]
                length = second & 0x7F
                offset = 2
                if length == 126:
                    if len(self.buffer) < 4:
                        self.buffer += self.sock.recv(65536)
                        continue
                    length = struct.unpack(">H", self.buffer[2:4])[0]
                    offset = 4
                elif length == 127:
                    if len(self.buffer) < 10:
                        self.buffer += self.sock.recv(65536)
                        continue
                    length = struct.unpack(">Q", self.buffer[2:10])[0]
                    offset = 10
                while len(self.buffer) < offset + length:
                    chunk = self.sock.recv(65536)
                    if not chunk:
                        raise RuntimeError("devtools socket closed")
                    self.buffer += chunk
                payload = self.buffer[offset:offset + length]
                self.buffer = self.buffer[offset + length:]
                return first & 0x0F, payload
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("devtools socket closed")
            self.buffer += chunk

    def call(self, method, params=None, timeout=60):
        self.next_id += 1
        message_id = self.next_id
        self._send(json.dumps({"id": message_id, "method": method,
                               "params": params or {}}).encode())
        deadline = time.time() + timeout
        fragments = b""
        while time.time() < deadline:
            opcode, payload = self._recv_frame()
            if opcode == 0x9:  # ping
                self._send(payload, opcode=0xA)
                continue
            if opcode == 0x8:
                raise RuntimeError("devtools closed the connection")
            fragments += payload
            if opcode in (0x0, 0x1):
                try:
                    message = json.loads(fragments)
                except json.JSONDecodeError:
                    continue
                fragments = b""
                if message.get("id") != message_id:
                    continue
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message.get("result", {})
        raise RuntimeError(f"timeout waiting for {method}")

    def evaluate(self, expression):
        result = self.call("Runtime.evaluate", {
            "expression": expression, "returnByValue": True, "awaitPromise": True,
        })
        if "exceptionDetails" in result:
            raise RuntimeError(result["exceptionDetails"].get("text", "evaluation failed"))
        return result.get("result", {}).get("value")

    def close(self):
        try:
            self._send(b"", opcode=0x8)
        finally:
            self.sock.close()


def find_chrome():
    for candidate in CHROME_CANDIDATES:
        if pathlib.Path(candidate).exists():
            return candidate
    found = shutil.which("chrome") or shutil.which("chromium") or shutil.which("google-chrome")
    if not found:
        sys.exit("no Chrome/Edge found; install one or edit CHROME_CANDIDATES")
    return found


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def launch():
    port = free_port()
    profile = tempfile.mkdtemp(prefix="fineract-docs-")
    process = subprocess.Popen([
        find_chrome(), "--headless=new", f"--remote-debugging-port={port}",
        f"--user-data-dir={profile}", "--ignore-certificate-errors",
        "--allow-insecure-localhost", "--no-first-run", "--no-default-browser-check",
        "--disable-gpu", "--hide-scrollbars", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + 40
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as response:
                pages = [t for t in json.loads(response.read()) if t["type"] == "page"]
            if pages:
                return process, pages[0]["webSocketDebuggerUrl"]
        except Exception:  # noqa: BLE001 - Chrome is still starting
            pass
        time.sleep(0.4)
    process.kill()
    sys.exit("Chrome did not expose a DevTools target within 40s")


WAIT_JS = """
new Promise((resolve) => {
  const deadline = Date.now() + %d;
  const tick = () => {
    if (document.body && document.body.innerText.trim().length > 0) return resolve(true);
    if (Date.now() > deadline) return resolve(false);
    setTimeout(tick, 100);
  };
  tick();
})
"""

CLICK_JS = """
(() => {
  const wanted = %s;
  const nodes = [...document.querySelectorAll('a, button, h4, mat-list-item, span')];
  const hit = nodes.find(n => n.innerText && n.innerText.trim() === wanted);
  if (!hit) return 'not-found';
  (hit.closest('button') || hit.closest('a[href]') || hit).click();
  return 'clicked';
})()
"""


def wait_selector(devtools, selector, timeout_ms=20000):
    expression = f"""
    new Promise((resolve) => {{
      const deadline = Date.now() + {timeout_ms};
      const tick = () => {{
        if (document.querySelector({json.dumps(selector)})) return resolve(true);
        if (Date.now() > deadline) return resolve(false);
        setTimeout(tick, 150);
      }};
      tick();
    }})
    """
    return devtools.evaluate(expression)


def login(devtools, attempts=3):
    for attempt in range(attempts):
        try:
            _login_once(devtools)
            return
        except RuntimeError as error:
            if attempt == attempts - 1:
                raise
            print(f"      login retry {attempt + 1}: {error}")


def _login_once(devtools):
    devtools.call("Page.navigate", {"url": BASE_URL})
    # The Angular bundle must finish booting before the reactive form exists;
    # a fixed sleep loses the race on a cold Chrome profile.
    for _ in range(60):
        time.sleep(0.5)
        ready = devtools.evaluate(
            "(() => { const i=[...document.querySelectorAll('input')]"
            ".filter(x=>x.type!=='checkbox'); return i.length >= 2; })()")
        if ready:
            break
    else:
        raise RuntimeError("login form never rendered")
    devtools.evaluate("""
    (() => {
      const set = (el, value) => {
        const setter = Object.getOwnPropertyDescriptor(el.constructor.prototype, 'value').set;
        setter.call(el, value);
        el.dispatchEvent(new Event('input', {bubbles: true}));
        el.dispatchEvent(new Event('change', {bubbles: true}));
        el.dispatchEvent(new Event('blur', {bubbles: true}));
      };
      const inputs = [...document.querySelectorAll('input')].filter(i => i.type !== 'checkbox');
      if (inputs.length < 2) return 'no-form';
      set(inputs[0], 'mifos');
      set(inputs[1], 'password');
      return 'filled';
    })()
    """)
    for _ in range(20):
        time.sleep(0.3)
        clicked = devtools.evaluate("""
        (() => {
          const button = [...document.querySelectorAll('button')]
            .find(b => b.innerText.trim() === 'Đăng nhập' && !b.disabled);
          if (!button) return 'no-button';
          button.click();
          return 'clicked';
        })()
        """)
        if clicked == "clicked":
            break
    for _ in range(60):
        time.sleep(0.5)
        if "/home" in (devtools.evaluate("location.hash") or ""):
            break
    else:
        raise RuntimeError("login did not reach #/home")
    # The legal disclaimer blocks every click until dismissed.
    devtools.evaluate("""
    (() => {
      const button = [...document.querySelectorAll('button')]
        .find(b => b.innerText.trim() === 'Đóng');
      if (button) button.click();
      return 'dismissed';
    })()
    """)
    time.sleep(0.6)


def audit(plan, images):
    """Report plan entries whose file is missing, and files no plan names."""
    planned = {f"{entry['out']}.webp" for entry in plan}
    present = {path.name for path in images.glob("*.webp")}
    return sorted(planned - present), sorted(present - planned)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("chapter")
    args = parser.parse_args()

    plan_path = TOOLS / "scenarios" / f"{args.chapter}.shots.json"
    if not plan_path.exists():
        sys.exit(f"missing shot plan {plan_path}")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    IMAGES.mkdir(parents=True, exist_ok=True)

    process, ws_url = launch()
    devtools = DevTools(ws_url)
    try:
        devtools.call("Page.enable")
        devtools.call("Runtime.enable")
        devtools.call("Emulation.setDeviceMetricsOverride", {**VIEWPORT, "deviceScaleFactor": 1, "mobile": False})
        login(devtools)
        failures = []
        for entry in plan:
            if entry.get("url"):
                devtools.call("Page.navigate", {"url": entry["url"]})
            else:
                devtools.call("Page.navigate", {"url": BASE_URL + "/" + entry["hash"]})
            # The shell renders before the resolver finishes; wait for it, then
            # for the data the shot is supposed to prove.
            wait_selector(devtools, "mat-sidenav, .app-user", 25000)
            if entry.get("expectRows"):
                wait_selector(devtools, "tbody tr", 25000)
            if entry.get("waitFor"):
                if not wait_selector(devtools, entry["waitFor"]):
                    print(f"FAIL  {entry['out']}: selector {entry['waitFor']!r} never appeared")
                    failures.append(entry["out"])
                    continue
            else:
                devtools.evaluate(WAIT_JS % 8000)
            time.sleep(entry.get("settle", 1.5))
            if entry.get("click"):
                result = devtools.evaluate(CLICK_JS % json.dumps(entry["click"]))
                if result != "clicked":
                    print(f"FAIL  {entry['out']}: could not click {entry['click']!r}")
                    failures.append(entry["out"])
                    continue
                time.sleep(entry.get("settle", 1.5))
            if entry.get("expectRows"):
                rows = devtools.evaluate("document.querySelectorAll('tbody tr').length")
                if not rows:
                    print(f"FAIL  {entry['out']}: no data rows rendered")
                    failures.append(entry["out"])
                    continue
            if entry.get("expect"):
                verdict = devtools.evaluate(f"Boolean({entry['expect']})")
                if not verdict:
                    print(f"FAIL  {entry['out']}: expectation failed — {entry['expect']}")
                    failures.append(entry["out"])
                    continue
            shot = devtools.call("Page.captureScreenshot", {
                "format": "webp", "quality": 82,
                "captureBeyondViewport": bool(entry.get("fullPage")),
            }, timeout=120)
            target = IMAGES / f"{entry['out']}.webp"
            target.write_bytes(base64.b64decode(shot["data"]))
            print(f"ok    {target.name}")
    finally:
        devtools.close()
        process.kill()
    missing, orphans = audit(plan, IMAGES)
    if orphans:
        print(f"note: {len(orphans)} image(s) in {IMAGES.name}/ not named by this plan: {', '.join(orphans[:4])}")
    if failures or missing:
        print(f"\n{len(failures) or len(missing)} image(s) not produced: "
              f"{', '.join(failures or missing)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
