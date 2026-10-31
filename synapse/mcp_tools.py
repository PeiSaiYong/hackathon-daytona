"""MCP server for Synapse.

Exposes the user's linked notes to any MCP client (Claude, ChatGPT, Cursor,
Claude Code). The heart of the product: when an AI reads a note it also gets
the notes it links to, so the AI receives the user's real context instead of
one isolated document.

Tools mirror the REST API in app.py; every tool is safe to call without prior
knowledge of the note titles — search_notes and list_recent are the entry
points. Responses are compact JSON strings.
"""

from __future__ import annotations

import json

from mcp.server.mcpserver import MCPServer

import graph

server = MCPServer(
    "Synapse",
    instructions=(
        "Synapse is the user's cloud note vault. Notes are markdown linked with "
        "[[Wikilinks]]; a note plus its links is the user's context. Prefer "
        "get_context() when answering questions about a topic, because the answer "
        "is usually spread across linked notes. Use create_note()/update_note() to "
        "write knowledge back, and always link new notes into the existing graph "
        "with [[Title]] mentions."
    ),
    version="0.1.0",
)


def _json(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1)


@server.tool()
def search_notes(query: str) -> str:
    """Search the user's notes by title and full text.

    Returns matching notes with a body snippet and how many notes each one links
    to. Start here when you know a topic ("pricing", "customer interview") but not
    the exact note title, then call read_note() or get_context() on a result."""
    return _json(graph.search_notes(query))


@server.tool()
def read_note(title: str) -> str:
    """Read one note by exact title.

    Returns the markdown body plus its outgoing links ([[Wikilinks]] in the body)
    and its backlinks (other notes that link to it). Use get_context() instead
    when you need the content of those linked notes as well, not just their names."""
    note = graph.get_note(title)
    if note is None:
        return _json({"error": f"no note titled {title!r}", "hint": "try search_notes(query)"})
    return _json(note)


@server.tool()
def get_context(title: str, depth: int = 2) -> str:
    """The full-context tool: one note plus every note connected to it, up to `depth` hops.

    Returns each note's body and how the notes connect (who links to whom). This
    is the right tool for answering questions about a decision, project or person:
    the answer is usually spread across several linked notes and none of them
    makes sense alone. `depth` 2 reaches friends-of-friends; keep it at 1-2 unless
    you truly need more."""
    ctx = graph.get_context(title, depth)
    if not ctx:
        return _json({"error": f"no note titled {title!r}", "hint": "try search_notes(query)"})
    return _json(ctx)


@server.tool()
def create_note(title: str, body: str) -> str:
    """Create a note (or replace its body if the title already exists).

    Write markdown. [[Note Title]] mentions are parsed into graph links
    automatically, and a mention of a title that does not exist yet creates that
    note as an empty stub. #hashtags become tags. ALWAYS mention at least one
    existing note with [[...]] so the new note is connected to the user's graph —
    use link_notes() or add the [[Title]] to the body."""
    return _json(graph.save_note(title, body))


@server.tool()
def update_note(title: str, body: str) -> str:
    """Replace the body of an existing note (or create it if missing).

    The body is the single source of truth: its [[Wikilinks]] and #tags are
    re-parsed and the graph edges are rewritten on every save. Pass the complete
    new body (read the note first if you only want to change part of it)."""
    return _json(graph.save_note(title, body))


@server.tool()
def link_notes(from_title: str, to_title: str) -> str:
    """Connect two notes by appending [[to_title]] to from_title's body.

    Both notes are created if they do not exist yet. This keeps the markdown
    readable as the single source of truth while the graph edge is derived from
    it. Use this to attach a new note to an existing topic."""
    return _json(graph.link_notes(from_title, to_title))


@server.tool()
def list_recent(limit: int = 10) -> str:
    """List the most recently edited notes (default 10).

    Good opening move in a new conversation to see what the user has been working
    on, and to discover note titles before searching."""
    return _json(graph.list_recent(limit))


@server.resource("note://{title}", mime_type="text/markdown", name="note")
def note_resource(title: str) -> str:
    """A note as markdown, addressable as note://<Title>."""
    note = graph.get_note(title)
    if note is None:
        return ""
    links = " ".join(f"[[{t}]]" for t in note["links"])
    backlinks = " ".join(f"[[{t}]]" for t in note["backlinks"])
    return f"{note['body']}\n\n---\nLinks: {links}\nBacklinks: {backlinks}\n"
