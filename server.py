"""Notes API and page in one file. Run: python3 server.py"""
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
DATA = FOLDER / "notes.json"
PAGES = {
    "/": ("index.html", "text/html"),
    "/styles.css": ("styles.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}


def load():
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []


def save(notes):
    temp = DATA.with_suffix(".tmp")
    temp.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(DATA)


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body=b"", kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, value):
        self.reply(status, json.dumps(value).encode())

    def local(self):
        # Refuse requests addressed to any other host name.
        host = self.headers.get("Host", "").split(":")[0]
        return host in ("localhost", "127.0.0.1")

    def do_GET(self):
        if not self.local():
            return self.reply(403)
        if self.path == "/notes":
            return self.send_json(200, load())
        if self.path not in PAGES:
            return self.reply(404)
        name, kind = PAGES[self.path]
        body = (FOLDER / name).read_bytes()
        # The page is served from here, so it can call the API on the same address.
        body = body.replace(b"http://localhost:8000", b"")
        self.reply(200, body, kind)

    def do_POST(self):
        # Requiring JSON stops other websites from adding notes behind your back.
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.reply(403)
        if self.path != "/notes":
            return self.reply(404)
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            title, text = str(data["title"]), str(data["text"])
        except (ValueError, KeyError, TypeError):
            return self.reply(400)
        notes = load()
        new_id = max((n["id"] for n in notes), default=0) + 1
        note = {"id": new_id, "title": title, "text": text}
        save(notes + [note])
        self.send_json(201, note)

    def do_DELETE(self):
        if not self.local():
            return self.reply(403)
        notes = load()
        left = [n for n in notes if self.path != f"/notes/{n['id']}"]
        if len(left) == len(notes):
            return self.reply(404)
        save(left)
        self.reply(204)

    def log_message(self, *args):
        pass


def main():
    for port in range(8000, 8011):
        try:
            server = HTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit("Ports 8000-8010 are all busy.")
    url = f"http://127.0.0.1:{port}"
    print(f"Notes are running at {url}\nKeep this window open. Ctrl+C stops.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
