"""Synapse: cloud linked notes + MCP server in one FastAPI app.

Run:  uvicorn app:app --host 0.0.0.0 --port 8000   (from the synapse/ folder)

- REST API under /api/   (reads open, writes need the bearer token)
- MCP server at /mcp     (streamable HTTP, every request needs the bearer token)
- Web editor at /        (static/index.html)
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

import graph  # noqa: E402
import mcp_tools  # noqa: E402

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("synapse")

TOKEN = os.environ.get("SYNAPSE_TOKEN", "")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        graph.ensure_schema()
        log.info("Neo4j schema ready")
    except Exception as exc:  # keep the app up so the UI can report the problem
        log.warning("Neo4j not reachable yet (%s) — set NEO4J_URI/USERNAME/PASSWORD", exc.__class__.__name__)
    if not TOKEN:
        log.warning("SYNAPSE_TOKEN is not set — /mcp and API writes are unauthenticated (dev only)")
    try:
        # Mounted Starlette apps do not receive lifespan events automatically.
        async with mcp_app.router.lifespan_context(mcp_app):
            yield
    finally:
        graph.close_driver()


app = FastAPI(title="Synapse", version="0.1.0", lifespan=lifespan)


@app.middleware("http")
async def require_bearer(request, call_next):
    """Auth: every /mcp request and every API write carries Bearer $SYNAPSE_TOKEN."""
    path = request.url.path
    needs_auth = path.startswith("/mcp") or (
        path.startswith("/api/") and request.method.upper() not in ("GET", "HEAD", "OPTIONS")
    )
    if needs_auth and TOKEN:
        header = request.headers.get("authorization", "")
        if header != f"Bearer {TOKEN}":
            return JSONResponse({"detail": "unauthorized: send 'Authorization: Bearer <SYNAPSE_TOKEN>'"}, status_code=401)
    return await call_next(request)


def _db_guard(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        log.exception("database call failed")
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc.__class__.__name__}")


# ---------------------------------------------------------------------------
# Notes

@app.get("/api/notes")
def api_list_notes():
    return _db_guard(graph.list_notes)


@app.get("/api/notes/{title}")
def api_get_note(title: str):
    note = _db_guard(graph.get_note, title)
    if note is None:
        raise HTTPException(status_code=404, detail=f"no note titled {title!r}")
    return note


@app.get("/api/notes/{title}/context")
def api_get_context(title: str, depth: int = 2):
    ctx = _db_guard(graph.get_context, title, depth)
    if not ctx:
        raise HTTPException(status_code=404, detail=f"no note titled {title!r}")
    return ctx


@app.post("/api/notes")
def api_create_note(payload: dict):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="title is required")
    return _db_guard(graph.save_note, title, payload.get("body") or "")


@app.put("/api/notes/{title}")
def api_update_note(title: str, payload: dict):
    return _db_guard(graph.save_note, title, payload.get("body") or "")


@app.delete("/api/notes/{title}")
def api_delete_note(title: str):
    if not _db_guard(graph.delete_note, title):
        raise HTTPException(status_code=404, detail=f"no note titled {title!r}")
    return {"deleted": title}


@app.post("/api/links")
def api_link_notes(payload: dict):
    return _db_guard(graph.link_notes, payload.get("from_title") or payload.get("from"), payload.get("to_title") or payload.get("to"))


@app.get("/api/search")
def api_search(q: str = ""):
    return _db_guard(graph.search_notes, q)


@app.get("/api/graph")
def api_graph():
    return _db_guard(graph.graph_data)


@app.get("/health")
def health():
    return {"ok": True, "service": "synapse"}


# ---------------------------------------------------------------------------
# Web app + MCP server (mounted last)

app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

mcp_app = mcp_tools.server.streamable_http_app(streamable_http_path="/", stateless_http=True)
app.mount("/mcp", mcp_app, name="mcp")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(BASE / "static" / "index.html")
