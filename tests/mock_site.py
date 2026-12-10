"""
tests/mock_site.py
------------------
A local stand-in for lk.rosreestr.ru, built from what was MEASURED on the real
one (2026-09-29), so every engine can be driven end to end with no network,
no key and no Russian exit:

  * the form uses the real page's ids — #query, #captcha,
    #realestateobjects-search — and the real captcha <img alt="captcha">
    shown through a blob: URL fetched with XHR, as the real page does;
  * GET  /account-back/captcha.png         a new image (and a new answer)
  * GET  /account-back/captcha/{text}      200 if right, 403 if wrong
  * POST /account-back/on                  the real response bodies from
                                           fixtures.json; 406 "Wrong captcha"
                                           for a wrong or already-spent answer
  * GET  /account-back/address/search      the real 100-line answer
  * the page fetches a NEW image after every search, and the search button
    is enabled only once the site's own check accepted the answer.

Three things the real page does that once sent 2Captcha the wrong picture
(manual audit, 2026-12-06/07), reproduced here so the engines are tested
against them:

  * a FIXED header, and a page that scrolls down to the answer after a
    search: a screenshot of the image's box then captured the header;
  * img.src changes some time AFTER the image's XHR has ended (the hook's
    "new image" event): read on that event, the image was the spent one;
  * the first image shows late: read early, it was a broken-image icon.

Every image is one solid colour that names it (image_colour). The "solver"
in the end-to-end test reads that colour back, so it answers for the
picture it was actually sent — the header, a stale image or a broken icon
get a wrong answer, exactly as from a real solver. Every second blob: URL
is revoked once shown, as a page may do, so both ways of reading the bytes
(the blob, and a canvas) are exercised.
"""

import struct
import zlib

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

FIXTURES = json.loads((Path(__file__).resolve().parent.parent / "fixtures.json")
                      .read_text(encoding="utf-8"))
KNOWN = {"77:01:0001044:3030": FIXTURES["on_found"]["body"]}

HEADER_RGB = (20, 40, 120)


def image_colour(n: int):
    """The solid colour of image number `n`: n in 1..199, every two colours
    at least 10 apart in a channel, so a re-encode cannot turn one into
    another."""
    return (40 + (n % 20) * 10, 200, 30 + (n // 20) * 20)


def image_number(rgb):
    """The image number a colour names, or None (the header, an icon, ...)."""
    for n in range(1, 200):
        if all(abs(a - b) <= 3 for a, b in zip(image_colour(n), rgb[:3])):
            return n
    return None


def answer_for(n: int) -> str:
    # Cyrillic, like most of the real ones.
    return f"ду{n:03d}"


def png(rgb, w=200, h=50) -> bytes:
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def centre_pixel(data: bytes):
    """(r, g, b) at the centre of an 8-bit RGB/RGBA PNG, or None."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat, w = 8, b"", None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            if depth != 8 or ctype not in (2, 6):
                return None
            bpp = 3 if ctype == 2 else 4
        elif kind == b"IDAT":
            idat += body
        pos += 12 + n
    raw, stride = zlib.decompress(idat), w * bpp
    prev, rows = bytearray(stride), []
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    row = rows[h // 2]
    x = (w // 2) * bpp
    return tuple(row[x:x + 3])

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>Личный кабинет</title>
<style>
 body { margin: 0; }
 #site-header { position: fixed; top: 0; left: 0; right: 0; height: 120px; z-index: 10;
                background: rgb(20, 40, 120); color: #fff; font: 32px sans-serif; }
 #personal-cabinet-root { padding-top: 140px; }
 #results.answered { min-height: 4000px; }
</style></head><body>
<div id="site-header">ВОПРОСЫ И КОНТАКТЫ</div>
<div id="personal-cabinet-root">
 <img alt="captcha" class="rros-ui-lib-captcha-content-img" src="" width="200" height="50">
 <button type="button" id="refresh"><span>Обновить картинку</span></button>
 <input type="text" id="captcha" name="captcha" placeholder="Введите символы">
 <input type="text" id="query" name="query">
 <button id="realestateobjects-search" disabled>НАЙТИ</button>
 <div id="results"></div>
</div>
<script>
(function () {
  var img = document.querySelector('img[alt=captcha]');
  var cap = document.getElementById('captcha');
  var q = document.getElementById('query');
  var btn = document.getElementById('realestateobjects-search');
  var ok = false, shown = 0;
  img.addEventListener('load', function () {
    // Every second image's blob: URL is revoked once it is on screen.
    if (img.src.indexOf('blob:') === 0 && shown % 2 === 0) URL.revokeObjectURL(img.src);
  });
  function loadCaptcha() {
    var x = new XMLHttpRequest();
    x.open('GET', '/account-back/captcha.png'); x.responseType = 'blob';
    x.onload = function () {
      // img.src changes AFTER the XHR has ended, as on the real page.
      setTimeout(function () { shown += 1; img.src = URL.createObjectURL(x.response); },
                 shown ? __SHOW_DELAY_MS__ : __FIRST_SHOW_DELAY_MS__);
    };
    x.send();
  }
  function update() { btn.disabled = !(ok && q.value); }
  cap.addEventListener('input', function () {
    ok = false; update();
    if (!cap.value) return;
    var x = new XMLHttpRequest();
    x.open('GET', '/account-back/captcha/' + encodeURIComponent(cap.value));
    x.onload = function () { ok = x.status === 200; update(); };
    x.send();
  });
  q.addEventListener('input', update);
  document.getElementById('refresh').addEventListener('click', loadCaptcha);
  btn.addEventListener('click', function () {
    var x = new XMLHttpRequest();
    x.open('POST', '/account-back/on');
    x.setRequestHeader('Content-Type', 'application/json');
    // The next image is fetched once the answer is in, as on the real page
    // (every live lookup answered 200 with the image still valid).
    x.onload = function () {
      var r = document.getElementById('results');
      r.textContent = x.responseText; r.className = 'answered';
      // The real page scrolls to the answer: the image is then above the
      // viewport, and the fixed header sits where it would be scrolled to.
      r.scrollIntoView();
      loadCaptcha();
    };
    x.send(JSON.stringify({filterType: 'cadastral', cadNumbers: [q.value], captcha: cap.value}));
  });
  loadCaptcha();
})();
</script></body></html>"""


class MockSite:
    """Run with `with MockSite() as site:`; `site.url` is the service page."""

    def __init__(self, wrong_checks=0, show_delay_ms=700, first_show_delay_ms=2500):
        self.answer = None
        self.spent = True
        self.counter = 0
        self.lookups = []
        self.wrong_checks = wrong_checks   # the first N checks answer 403 anyway
        self.page = (PAGE.replace("__SHOW_DELAY_MS__", str(int(show_delay_ms)))
                     .replace("__FIRST_SHOW_DELAY_MS__", str(int(first_show_delay_ms))))
        self._lock = threading.Lock()

    def _new_answer(self):
        with self._lock:
            self.counter += 1
            self.answer = answer_for(self.counter)
            self.spent = False
            return self.counter

    def __enter__(self):
        site = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):  # quiet
                pass

            def _send(self, code, body=b"", ctype="application/json"):
                if isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                path = urlparse(self.path).path
                if path == "/eservices/real-estate-objects-online":
                    return self._send(200, site.page, "text/html; charset=utf-8")
                if path == "/account-back/captcha.png":
                    n = site._new_answer()
                    return self._send(200, png(image_colour(n)), "image/png")
                if path.startswith("/account-back/captcha/"):
                    text = unquote(path.rsplit("/", 1)[1])
                    good = text == site.answer and not site.spent
                    if good and site.wrong_checks > 0:
                        # Forced refusal of a COMPLETE right answer, and the
                        # image is replaced as the real page does on refresh.
                        site.wrong_checks -= 1
                        site.spent = True
                        return self._send(403, '{"error":"Wrong captcha"}')
                    return self._send(200 if good else 403, "" if good else '{"error":"Wrong captcha"}')
                if path == "/account-back/address/search":
                    return self._send(200, FIXTURES["address_search"]["body"])
                if path == "/_test/answer":
                    return self._send(200, site.answer or "", "text/plain; charset=utf-8")
                return self._send(404, '{"error":"not found"}')

            def do_POST(self):
                path = urlparse(self.path).path
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n) or b"{}")
                if path != "/account-back/on":
                    return self._send(404, "{}")
                site.lookups.append(body)
                if body.get("captcha") != site.answer or site.spent:
                    return self._send(406, '{"error":"Wrong captcha"}')
                site.spent = True
                number = (body.get("cadNumbers") or [None])[0]
                return self._send(200, KNOWN.get(number, '{"elements":[],"count":0}'))

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host, port = self.server.server_address
        self.base = f"http://{host}:{port}"
        self.url = f"{self.base}/eservices/real-estate-objects-online"
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
