"""Neo4j layer for Synapse: schema, note CRUD, wikilinks, tags, graph queries.

Data model (see the build spec):
    (:Note {id, title, body, created_at, updated_at})
    (:Note)-[:LINKS_TO]->(:Note)     derived from [[wikilinks]] in the body
    (:Note)-[:TAGGED]->(:Tag {name}) derived from #tags in the body
"""

from __future__ import annotations

import os
import re
from datetime import datetime, timezone

from neo4j import GraphDatabase

# ---------------------------------------------------------------------------
# Connection

_driver = None


def get_driver():
    """Return the process-wide Neo4j driver, built from NEO4J_* env vars."""
    global _driver
    if _driver is None:
        uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        user = os.environ.get("NEO4J_USERNAME", "neo4j")
        password = os.environ.get("NEO4J_PASSWORD", "neo4j")
        _driver = GraphDatabase.driver(uri, auth=(user, password))
    return _driver


def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None


def _run(query, **params):
    with get_driver().session() as session:
        result = session.run(query, **params)
        return [dict(record) for record in result]


def ensure_schema():
    """Idempotently create the constraints the model needs."""
    _run("CREATE CONSTRAINT note_title IF NOT EXISTS FOR (n:Note) REQUIRE n.title IS UNIQUE")
    _run("CREATE CONSTRAINT tag_name IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE")


# ---------------------------------------------------------------------------
# Body parsing: [[wikilinks]] and #tags

WIKILINK_RE = re.compile(r"\[\[([^\[\]\|#]+?)(?:#[^\[\]\|]*?)?(?:\|[^\[\]]*?)?\]\]")
TAG_RE = re.compile(r"(?<![\w/\\])#([A-Za-z][\w/-]*)")


def parse_wikilinks(body: str) -> list[str]:
    """Unique link target titles, in order of first appearance."""
    seen, out = set(), []
    for match in WIKILINK_RE.finditer(body or ""):
        title = match.group(1).strip()
        if title and title not in seen:
            seen.add(title)
            out.append(title)
    return out


def parse_tags(body: str) -> list[str]:
    seen, out = set(), []
    for match in TAG_RE.finditer(body or ""):
        name = match.group(1).strip()
        if name and name not in seen:
            seen.add(name)
            out.append(name)
    return out


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _note_row(node) -> dict:
    return {
        "id": node.get("id"),
        "title": node.get("title"),
        "body": node.get("body") or "",
        "created_at": node.get("created_at"),
        "updated_at": node.get("updated_at"),
    }


# ---------------------------------------------------------------------------
# Note CRUD

def save_note(title: str, body: str) -> dict:
    """Create or replace a note, then rewrite its outgoing links and tags.

    A [[wikilink]] to a title that does not exist yet is created as a stub
    note (empty body) so the link is always resolvable.
    """
    title = (title or "").strip()
    if not title:
        raise ValueError("title is required")
    body = body or ""
    links = parse_wikilinks(body)
    tags = parse_tags(body)
    now = _now()

    rows = _run(
        """
        MERGE (n:Note {title: $title})
        ON CREATE SET n.id = randomUUID(), n.created_at = $now
        SET n.body = $body, n.updated_at = $now
        WITH n
        OPTIONAL MATCH (n)-[r:LINKS_TO]->(:Note)
        DELETE r
        WITH DISTINCT n
        OPTIONAL MATCH (n)-[t:TAGGED]->(:Tag)
        DELETE t
        WITH DISTINCT n
        FOREACH (target IN $links |
            MERGE (m:Note {title: target})
            ON CREATE SET m.id = randomUUID(), m.body = '', m.created_at = $now, m.updated_at = $now
            MERGE (n)-[:LINKS_TO]->(m))
        WITH DISTINCT n
        FOREACH (tag IN $tags |
            MERGE (t2:Tag {name: tag})
            MERGE (n)-[:TAGGED]->(t2))
        RETURN n
        """,
        title=title,
        body=body,
        now=now,
        links=links,
        tags=tags,
    )
    return get_note(title) if rows else {"title": title, "body": body}


def get_note(title: str) -> dict | None:
    """A note with its outgoing links and backlinks."""
    rows = _run(
        """
        MATCH (n:Note {title: $title})
        OPTIONAL MATCH (n)-[:LINKS_TO]->(out:Note)
        OPTIONAL MATCH (back:Note)-[:LINKS_TO]->(n)
        RETURN n,
               collect(DISTINCT out.title) AS links,
               collect(DISTINCT back.title) AS backlinks
        """,
        title=title,
    )
    if not rows:
        return None
    row = rows[0]
    note = _note_row(row["n"])
    note["links"] = sorted(t for t in (row["links"] or []) if t)
    note["backlinks"] = sorted(t for t in (row["backlinks"] or []) if t)
    return note


def delete_note(title: str) -> bool:
    rows = _run("MATCH (n:Note {title: $title}) DETACH DELETE n RETURN count(*) AS gone", title=title)
    return bool(rows and rows[0]["gone"])


def list_notes() -> list[dict]:
    rows = _run(
        """
        MATCH (n:Note)
        OPTIONAL MATCH (n)-[:LINKS_TO]->(out:Note)
        RETURN n, count(out) AS link_count
        ORDER BY n.updated_at DESC
        """
    )
    out = []
    for row in rows:
        note = _note_row(row["n"])
        note["link_count"] = row["link_count"]
        out.append(note)
    return out


def list_recent(limit: int = 10) -> list[dict]:
    rows = _run(
        """
        MATCH (n:Note)
        OPTIONAL MATCH (n)-[:LINKS_TO]->(out:Note)
        RETURN n, count(out) AS link_count
        ORDER BY n.updated_at DESC
        LIMIT $limit
        """,
        limit=int(limit),
    )
    out = []
    for row in rows:
        note = _note_row(row["n"])
        note["link_count"] = row["link_count"]
        out.append(note)
    return out


def search_notes(query: str) -> list[dict]:
    """Title + body search. Returns titles, snippets and link counts."""
    q = (query or "").strip().lower()
    if not q:
        return []
    rows = _run(
        """
        MATCH (n:Note)
        WHERE toLower(n.title) CONTAINS $q OR toLower(n.body) CONTAINS $q
        OPTIONAL MATCH (n)-[:LINKS_TO]->(out:Note)
        RETURN n, count(out) AS link_count,
               CASE WHEN toLower(n.title) CONTAINS $q THEN 0 ELSE 1 END AS rank
        ORDER BY rank, n.updated_at DESC
        LIMIT 25
        """,
        q=q,
    )
    out = []
    for row in rows:
        note = _note_row(row["n"])
        out.append(
            {
                "title": note["title"],
                "snippet": _snippet(note["body"], q),
                "link_count": row["link_count"],
                "updated_at": note["updated_at"],
            }
        )
    return out


def _snippet(body: str, q: str, width: int = 140) -> str:
    text = " ".join((body or "").split())
    idx = text.lower().find(q)
    if idx < 0:
        return text[:width]
    start = max(0, idx - width // 3)
    piece = text[start : start + width]
    return ("…" if start > 0 else "") + piece + ("…" if start + width < len(text) else "")


def link_notes(from_title: str, to_title: str) -> dict:
    """Add a link by appending [[to_title]] to the source body (markdown stays the source of truth)."""
    from_title = (from_title or "").strip()
    to_title = (to_title or "").strip()
    if not from_title or not to_title:
        raise ValueError("from_title and to_title are required")
    existing = get_note(from_title)
    body = existing["body"] if existing else ""
    if to_title not in parse_wikilinks(body):
        body = (body + "\n\n" if body else "") + f"[[{to_title}]]"
    return save_note(from_title, body)


# ---------------------------------------------------------------------------
# Graph queries

def get_context(title: str, depth: int = 2) -> dict:
    """The note plus everything connected up to `depth` hops, with how it connects."""
    depth = max(1, min(int(depth or 1), 5))
    rows = _run(
        """
        MATCH (center:Note {title: $title})
        MATCH path = (center)-[:LINKS_TO*0..%d]-(other:Note)
        WITH center, collect(DISTINCT other) AS nodes
        UNWIND nodes AS n
        OPTIONAL MATCH (n)-[r:LINKS_TO]->(m:Note)
        WHERE m IN nodes
        RETURN center, nodes, collect(DISTINCT {source: n.title, target: m.title}) AS edges
        """ % depth,
        title=title,
    )
    if not rows:
        return {}
    row = rows[0]
    nodes = [_note_row(n) for n in row["nodes"] or []]
    edges = [e for e in row["edges"] or [] if e.get("source") and e.get("target")]
    for node in nodes:
        node["links"] = sorted(e["target"] for e in edges if e["source"] == node["title"])
        node["backlinks"] = sorted(e["source"] for e in edges if e["target"] == node["title"])
    return {"center": title, "depth": depth, "nodes": nodes, "edges": edges}


def graph_data() -> dict:
    """Everything the force-graph view needs: nodes and links."""
    rows = _run(
        """
        MATCH (n:Note)
        OPTIONAL MATCH (n)-[r:LINKS_TO]->(m:Note)
        OPTIONAL MATCH (n)-[:TAGGED]->(t:Tag)
        RETURN n, collect(DISTINCT m.title) AS links, collect(DISTINCT t.name) AS tags
        """
    )
    nodes, links = [], []
    for row in rows:
        note = _note_row(row["n"])
        nodes.append(
            {
                "id": note["title"],
                "title": note["title"],
                "tags": [t for t in (row["tags"] or []) if t],
                "stub": not (note["body"] or "").strip(),
                "updated_at": note["updated_at"],
            }
        )
        for target in row["links"] or []:
            if target:
                links.append({"source": note["title"], "target": target})
    return {"nodes": nodes, "links": links}
