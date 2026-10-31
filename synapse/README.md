# Synapse

Linked markdown notes, backlinks and a Neo4j graph, shared with AI through MCP.
One FastAPI process serves the editor, REST API and streamable HTTP MCP endpoint.
No frontend build step. Seed data is fictional.

## Local setup (macOS / Homebrew)

Run these from the vault root. Use Python 3.14, **not** the system Python 3.9.
Keep dependencies outside this iCloud-synced vault:

```sh
python3.14 -m venv "$HOME/.venvs/synapse"  # skip if already created
"$HOME/.venvs/synapse/bin/python" -m pip install -r synapse/requirements.txt
cd synapse
```

`app.py` and `seed.py` automatically load `synapse/.env`. The local smoke-test
setup already created this file with generated development credentials; preserve it.
For a new installation only, copy `.env.example` to `.env` and fill it using a
local editor. Never commit, print or share `.env` or put its values in notes.

| Variable | Local use |
| --- | --- |
| `NEO4J_URI` | `bolt://localhost:7687` |
| `NEO4J_USERNAME` | Neo4j's local administrator username |
| `NEO4J_PASSWORD` | Your local database password |
| `SYNAPSE_TOKEN` | A long random bearer token; required for writes and MCP |
| `DAYTONA_API_KEY` | Not needed locally; needed by `deploy.py` |

Neo4j 2026.10.1 is installed through Homebrew. For the prepared local environment:

```sh
neo4j start                  # unnecessary if it is already running
neo4j status
```

For a **fresh, unused** Neo4j installation, set the initial password before its
first start. This reads the password from `.env` without showing it:

```sh
"$HOME/.venvs/synapse/bin/python" - <<'PY'
import os, subprocess
from dotenv import load_dotenv
load_dotenv('.env')
result = subprocess.run(
    ['neo4j-admin', 'dbms', 'set-initial-password', os.environ['NEO4J_PASSWORD']],
    capture_output=True,
)
if result.returncode:
    raise SystemExit('Initial-password setup failed; credentials/output not displayed.')
print('Initial password configured.')
PY
neo4j start
```

Do not use initial-password setup to reset an existing database. Use its existing
credentials instead. No Docker is needed.

## Start the app and seed the demo

From `synapse/`:

```sh
"$HOME/.venvs/synapse/bin/python" -m uvicorn app:app --host 0.0.0.0 --port 8001
```

Open **http://localhost:8001**. Port 8000 is already used by an unrelated local
service on this machine, so the verified local command uses 8001. Deployment can
still use 8000. The smoke-test app may already be running on 8001; do not start a
second copy. Use `neo4j stop` when the local database is no longer needed.

In a second terminal, from `synapse/`:

```sh
"$HOME/.venvs/synapse/bin/python" seed.py
```

Expected: **15 demo notes and 69 demo links**. Rerunning replaces those 15 named
notes but preserves unrelated notes. Do not edit demo titles you want to preserve
and then rerun the seed. The graph contains pricing, customer interviews,
architecture, launch and roadmap clusters, with tags on every seeded note.

Click **Token** in the editor and enter the `SYNAPSE_TOKEN` from your private
local `.env` to enable saving/deleting. Click **Graph**, then a node to open it.
Markdown preview and graph rendering load CDN scripts, so the browser needs internet.

## REST smoke test with curl

Run from `synapse/` in a local shell. This imports variables without printing them.
Keep shell tracing (`set -x`) **off**. These commands assume the shell-compatible
`.env` format shown in `.env.example` (quote any values containing shell characters).

```sh
set -a
. ./.env
set +a
BASE=http://localhost:8001

# Health, notes and seeded graph: reads do not require a token.
curl -fsS "$BASE/health"
curl -fsS "$BASE/api/notes"
curl -fsS "$BASE/api/graph"

# Create: creates Curl Target as a stub and adds a #demo tag.
curl -fsS -X POST "$BASE/api/notes" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" -H 'Content-Type: application/json' \
  -d '{"title":"Curl Demo","body":"Hello [[Curl Target]] #demo"}'

# Read target: backlinks should include Curl Demo.
curl -fsS "$BASE/api/notes/Curl%20Target"
curl -fsS "$BASE/api/notes/Curl%20Demo/context?depth=2"
curl -fsS "$BASE/api/search?q=Curl"

# Replace body: removes the outgoing link and the target's stale backlink.
curl -fsS -X PUT "$BASE/api/notes/Curl%20Demo" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" -H 'Content-Type: application/json' \
  -d '{"body":"Updated text #demo"}'

# Add a link using the REST helper (also appends a wikilink to the markdown).
curl -fsS -X POST "$BASE/api/links" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" -H 'Content-Type: application/json' \
  -d '{"from_title":"Curl Demo","to_title":"Curl Target"}'

# Delete both smoke notes.
curl -fsS -X DELETE "$BASE/api/notes/Curl%20Demo" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN"
curl -fsS -X DELETE "$BASE/api/notes/Curl%20Target" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN"

# Negative auth check: must return HTTP 401, not create a note.
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/api/notes" \
  -H 'Content-Type: application/json' -d '{"title":"Unauthorized"}'
```

Titles in REST paths must be URL-encoded. `PUT` replaces the whole body and can
also create a missing title. Links and tags are rebuilt from markdown on every save.

## MCP smoke test with curl

Same shell as above. Use `/mcp/` directly with curl to avoid a mount redirect;
MCP clients can use `/mcp` if they follow redirects. The transport is stateless,
so these requests do not need a session ID. Responses use SSE (`data:` lines).

```sh
curl -fsS -N "$BASE/mcp/" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl-smoke","version":"1.0"}}}'

curl -fsS -N "$BASE/mcp/" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'

curl -fsS -N "$BASE/mcp/" \
  -H "Authorization: Bearer $SYNAPSE_TOKEN" \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_context","arguments":{"title":"Pricing decision","depth":2}}}'

# Without a bearer token, MCP must return HTTP 401.
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/mcp/"
```

Tools: `search_notes`, `read_note`, `get_context`, `create_note`, `update_note`,
`link_notes`, `list_recent`. Resources: `note://{title}` (URL-encode spaces).
For the demo, ask why we chose our price: the context includes both customer
interviews. Then ask the AI to create a recap linked to `[[Q4 roadmap]]` and
reopen the graph to see the new node.

## Verified locally / deployment boundaries

The local smoke run verified REST CRUD, bearer enforcement, stub creation,
backlinks, stale-edge removal, two-hop context, seeded nodes/edges/tags, MCP
initialization, all seven advertised tools, a pricing context call, a note
resource read and MCP write-back visible through REST.

`app.py` explicitly enters the mounted MCP app's lifespan; without this the
SDK's task group is not started and MCP returns HTTP 500.

This is a hackathon MVP: REST reads are public, and an empty `SYNAPSE_TOKEN`
allows unauthenticated writes/MCP for development. Always set it before sharing.
`/health` only proves the process is alive; test `/api/notes` to check the database.
The prepared `.env` is local-only: a Daytona sandbox cannot reach this laptop's
`localhost` database. Remote deployment needs cloud-reachable Neo4j credentials.
Remote MCP also needs the SDK's allowed-host configuration to accept the actual
preview hostname. Deployment is owned separately by `deploy.py`; local smoke
success is not proof that a remote preview or AI client connection works.
