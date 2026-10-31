# Build prompt: cloud linked-notes app with MCP (Daytona HackSprint SG, 31 Oct 2026)

Copy everything below the line into your coding agent.

---

You are building a hackathon MVP. Hacking ends at 6:30 PM today and the demo is 3 minutes live, so ship something that works end to end before adding anything else. Build in phases. Every phase must leave the app running and demoable.

## The user (why this exists)

I'm someone who thinks with AI all day: Claude for writing, ChatGPT for research, Cursor for code. My problem:

- Every AI starts from zero. I keep re-pasting the same context: my project notes, my decisions, my meeting notes.
- My real notes live in Obsidian on my laptop, so no cloud AI can see them.
- When I do paste notes in, the AI only sees that one note, not the notes it links to. The relationships are where my thinking actually lives.

What I want: one cloud home for my notes that any AI can plug into through MCP. I link notes with `[[wikilinks]]` like in Obsidian. When an AI reads a note it also gets the connected notes, so it has my full context. The AI can also write notes back for me and link them in.

## Product: name it "Synapse" (rename later if you like)

1. **Web app**: create, edit and delete markdown notes. Typing `[[Note Title]]` creates a link, and a link to a note that doesn't exist creates that note as a stub. Each note shows its backlinks. There's also a graph view of every note and link, like Obsidian's graph.
2. **MCP server**: a remote MCP endpoint (streamable HTTP) that any MCP client can connect to with a URL and a bearer token: Claude Desktop, Claude Code, Cursor, ChatGPT.
3. **Graph storage**: notes and links live in a graph database, so "give me this note plus everything 2 hops away" is a single query.

## Hackathon criteria to hit (judges score these)

- **Completeness**: a working MVP, demoed live.
- **Innovation**: notes as a graph that any AI can reach through MCP.
- **Real problem**: AI context fragmentation (see "The user" above).
- **Sponsor products** (Daytona, Neo4j, Nosana): use Daytona and Neo4j as core pieces. Nosana is a stretch goal.

## Stack (keep it simple)

- **Backend**: Python 3.11+, FastAPI, and the official `mcp` Python SDK (FastMCP) mounted on the same app with streamable HTTP transport at `/mcp`.
- **Database**: Neo4j AuraDB Free (cloud), using the official `neo4j` Python driver.
- **Frontend**: one static `index.html` served by FastAPI. Plain JS, a markdown editor (textarea plus a rendered preview is fine), and a graph view using `force-graph` from a CDN. No build step.
- **Hosting**: the app runs inside a **Daytona sandbox** and is exposed through its public preview URL. Write a `deploy.py` that uses the Daytona Python SDK (`pip install daytona`, reads `DAYTONA_API_KEY` from the environment) to create the sandbox, upload the code, install deps, start the server on a port, and print the preview URL.
- **Secrets**: read everything from environment variables or `.env`: `DAYTONA_API_KEY`, `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `SYNAPSE_TOKEN`. Never hardcode a secret and never print one. Include a `.env.example`.

## Data model (Neo4j)

- `(:Note {id, title, body, created_at, updated_at})`, with a unique constraint on `title`.
- `(:Note)-[:LINKS_TO]->(:Note)`, derived from `[[wikilinks]]` in the body. Re-parse and rewrite a note's outgoing links every time it is saved.
- `(:Tag {name})` with `(:Note)-[:TAGGED]->(:Tag)`, parsed from `#tags` in the body.

## MCP tools (this is the heart of the product, so make the descriptions excellent so the AI uses them well)

- `search_notes(query)`: title and full-text search. Returns titles, snippets and link counts.
- `read_note(title)`: the note body plus its outgoing links and backlinks.
- `get_context(title, depth=2)`: the note plus every connected note up to `depth` hops, with each note's body and how it connects. This is the "full context" tool.
- `create_note(title, body)`: creates a note. Wikilinks and tags are parsed automatically.
- `update_note(title, body)`: replaces a note's body and re-links it.
- `link_notes(from_title, to_title)`: adds a link. Appends `[[to_title]]` to the source note so the markdown stays the single source of truth.
- `list_recent(limit=10)`: the most recently edited notes.

Also expose each note as an MCP resource at `note://{title}`.

**Auth**: every `/mcp` request and every API write must carry `Authorization: Bearer $SYNAPSE_TOKEN`. The preview URL is public, so this matters.

## Phases

1. **Core (target: 45 min)**: Neo4j connection and schema, a REST API for note CRUD with wikilink parsing, and a basic web editor with backlinks. Run it locally.
2. **MCP (target: 30 min)**: the tools above, mounted at `/mcp`. Test with the MCP Inspector (`npx @modelcontextprotocol/inspector`), then connect Claude Code with `claude mcp add --transport http synapse <url>/mcp --header "Authorization: Bearer <token>"`.
3. **Daytona deploy (target: 20 min)**: `deploy.py` gets it running in a sandbox. Confirm the preview URL works from the web and from an MCP client.
4. **Graph view and seed data (target: 20 min)**: the force-graph view (click a node to open the note) and a `seed.py` that loads about 15 interlinked demo notes. Example: a fake startup with notes like "Project Atlas", "Pricing decision", "Customer interview: Mei", "Q4 roadmap", all linked.
5. **Stretch, only if 1 to 4 are solid**:
   - (a) A "Run in sandbox" button on fenced code blocks inside a note. It executes the code in a fresh Daytona sandbox and appends the output to the note. This is a second, more native Daytona use.
   - (b) Auto-suggested links: embed the notes with a model hosted on Nosana GPUs and suggest related notes that aren't linked yet.

## Demo script to optimise for (3 minutes)

1. Show the graph of seeded notes, then open one and show its backlinks.
2. In Claude, which is connected to Synapse over MCP, ask: "What did we decide about pricing and why?" Claude calls `get_context("Pricing decision")` and answers using linked notes it was never shown.
3. Ask Claude: "Write up today's hackathon as a note and link it to Q4 roadmap." It calls `create_note`, the graph view refreshes, and the new node appears connected.
4. Close with the pitch: "It's in the cloud on Daytona, the graph is Neo4j, and it plugs into any AI."

## Working rules

- Before writing code, give me a short plan with the file tree, then build phase 1 straight away. Don't wait for approval on obvious choices.
- After each phase, tell me exactly how to run and test it, and what's left.
- Keep it to a handful of files: `app.py`, `graph.py`, `mcp_tools.py`, `static/index.html`, `deploy.py`, `seed.py`, `requirements.txt`, `.env.example`, `README.md`.
- If something blocks you (a missing credential, a failed install), stop and tell me in one line what you need. Don't work around it silently.
