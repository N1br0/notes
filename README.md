# Notes frontend

Plain HTML, CSS and JavaScript. No libraries, no build step.

## Quick start

```bash
python3 server.py
```

This runs a small API, serves the page and opens it in the browser. Notes are saved in `notes.json`. Keep the terminal window open while you use it.

The rest of this file is for using the page with your own API instead.

## 1. Start the API first

The page needs the notes API running at `http://localhost:8000`. The API is not part of this folder.

## 2. Open the page

From this folder:

```bash
python3 -m http.server 5500 --bind 127.0.0.1
```

Then open <http://localhost:5500>.

Double-clicking `index.html` may also work, but only if the API accepts requests from a `file://` page (origin `null`).

## What the page expects from the API

| Action | Request | Body |
|---|---|---|
| List notes | `GET /notes` | returns `[{ "id": 1, "title": "...", "text": "..." }]` |
| Add a note | `POST /notes` | sends `{ "title": "...", "text": "..." }` |
| Delete a note | `DELETE /notes/{id}` | none |

If your API differs, edit the requests in `app.js`. The address is `API_URL` at the top of that file.

## CORS

The page and the API run on different ports, so the API must allow the origin `http://localhost:5500`, including the `DELETE` method and the `Content-Type` header.

## On a phone

The layout fits a phone screen, but `localhost` on a phone means the phone itself. To use it from a phone, serve the page without `--bind 127.0.0.1`, run the API so it is reachable on your network, set `API_URL` to your computer's IP address, and allow that page origin in CORS. Do this only on a network you trust.
