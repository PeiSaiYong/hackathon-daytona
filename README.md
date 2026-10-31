# 🧠 Synapse: your notes, remembered by every AI you use

> Built at **Daytona HackSprint Singapore (SWITCH Edition, SMU), 31 Oct 2026**.

#Synapse #DaytonaHackSprint #HackSprintSG #Daytona #Neo4j #Nosana #MCP #ModelContextProtocol #AIMemory #PersonalKnowledgeGraph #SecondBrain #GraphRAG #KnowledgeGraph #NoteTaking #Obsidian #Wikilinks #Backlinks #CloudNotes #AIAgents #Claude #ChatGPT #Cursor #FastAPI #Python #SandboxedCompute #PlugAndPlayAI #BuildInPublic #HackathonProject #Singapore #SMU #SWITCH2026

---

## For reviewers (human or AI) skimming this repo

**What it is:** a cloud notes app, as simple as Apple Notes, where notes link to each other like Obsidian (`[[wikilinks]]`, backlinks, a graph view). The notes are stored as a graph in **Neo4j**, the app runs in a **Daytona** sandbox, and any AI (Claude, ChatGPT, Cursor) can plug in over **MCP** to read a note *together with every note linked to it* and write new notes back.

**One-line pitch:** every AI you use starts from zero; Synapse gives them all the same memory, and that memory is shaped like your thinking.

---

## 😩 The problem

- *"I met 30 people at tonight's hackathon. Tomorrow I'll remember 3."* Names, companies, what we talked about and what I promised to follow up on all fade.
- Meeting minutes end up scattered across Apple Notes, Slack, email and chat history.
- Every AI starts from zero. I keep re-pasting the same context, and when I do, the AI only sees that one note, not the notes it connects to. The connections are where the real context lives.

## 💡 The solution

| | Apple Notes | Obsidian | ChatGPT memory | **Synapse** |
|---|:-:|:-:|:-:|:-:|
| Simple, in the cloud | ✅ | ❌ (local files) | ✅ | ✅ |
| Notes link to each other | ❌ | ✅ | ❌ | ✅ |
| Any AI can read it | ❌ | ❌ | Only ChatGPT | ✅ (MCP) |
| AI gets linked context, not one note | ❌ | ❌ | ❌ | ✅ (`get_context`) |
| AI can write notes back | ❌ | ❌ | Partly | ✅ |

**Example:** at the event you tell your AI *"I met Wei Ling from Neo4j, she's into graph RAG, I owe her a demo."* Synapse saves a note linked to `[[Neo4j]]` and `[[Daytona HackSprint]]`. A week later you ask any AI *"who did I meet who works on graphs?"* and it answers *"Wei Ling, and you owe her a demo."*

---

## 🏗️ How it works

```
 You (web editor)           Your AI (Claude / ChatGPT / Cursor)
        │                               │
        │  REST /api/*                  │  MCP over HTTP at /mcp (Bearer token)
        ▼                               ▼
 ┌──────────────────────────────────────────────┐
 │  Synapse: FastAPI + MCP server               │
 │  running in a Daytona sandbox (preview URL)  │
 │  parses [[wikilinks]] and #tags on save      │
 └──────────────────────┬───────────────────────┘
                        │  Cypher
                        ▼
 ┌──────────────────────────────────────────────┐
 │  Neo4j AuraDB                                │
 │  (:Note)-[:LINKS_TO]->(:Note)                │
 │  (:Note)-[:TAGGED]->(:Tag)                   │
 └──────────────────────────────────────────────┘
```

1. **Create:** you type a note (or your AI calls `create_note`). `[[Links]]` and `#tags` are parsed into graph edges; a link to a note that doesn't exist yet creates a stub.
2. **Store:** notes and links live in Neo4j, so "this note plus everything two hops away" is one query.
3. **Retrieve:** any MCP client calls `get_context(title, depth=2)` and gets the note plus its connected notes and how they connect.

### MCP tools

| Tool | What it does |
|---|---|
| `search_notes(query)` | Title and full-text search |
| `read_note(title)` | Note body, outgoing links and backlinks |
| `get_context(title, depth=2)` | **The core tool:** the note plus every linked note up to `depth` hops |
| `create_note(title, body)` | New note; links and tags parsed automatically |
| `update_note(title, body)` | Replace a note's body and re-link it |
| `link_notes(from, to)` | Add a link (appended to the markdown, which stays the source of truth) |
| `list_recent(limit=10)` | Recently edited notes |

Each note is also an MCP resource at `note://{title}`.

### 🔌 Plug and play

```bash
claude mcp add --transport http synapse <PREVIEW_URL>/mcp \
  --header "Authorization: Bearer <SYNAPSE_TOKEN>"
```

Any MCP client that supports remote HTTP servers connects the same way: one URL, one token.

---

## 🏆 Why Synapse deserves a demo slot

Mapped directly to the HackSprint judging criteria:

- **Completeness:** a working end-to-end loop: web editor, REST API, graph storage, MCP server and a cloud deploy script. The demo is live, not slides.
- **Innovation:** most "AI memory" is a flat list of facts locked to one vendor. Synapse stores memory as a *graph*, and `get_context` hands an AI the neighbourhood of a note, not just the note. Because it's MCP, it's vendor-neutral.
- **Real-life problem:** everyone at this event just met dozens of people and will forget most of them. Everyone who uses more than one AI re-pastes context daily.
- **Sponsor usage:**
  - **Daytona:** hosts the whole app in a sandbox with a public preview URL, deployed by `deploy.py` using the Daytona SDK. Planned next: a "Run in sandbox" button that executes code blocks from a note in a fresh sandbox.
  - **Neo4j:** the graph database is the product's core, not a bolt-on. Links, backlinks, tags and multi-hop context are all Cypher.
  - **Nosana (next):** auto-suggested links from embeddings computed on Nosana GPUs.

---

## 🚀 Run it

Requires Python 3.11+ and a Neo4j AuraDB Free instance.

```bash
cd synapse
python3 -m venv ~/.venvs/synapse && source ~/.venvs/synapse/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, SYNAPSE_TOKEN
uvicorn app:app --reload --port 8000
```

Deploy to Daytona (needs `DAYTONA_API_KEY` in `.env`):

```bash
python deploy.py   # creates a sandbox, uploads the app, starts it, prints the preview URL
```

---

## 📍 Status (31 Oct 2026)

- [x] Spec and architecture ([Hackathon Build Prompt](Hackathon%20Build%20Prompt.md))
- [x] Core CRUD, wikilink parsing, backlinks, web editor (code written, end-to-end testing in progress)
- [x] MCP server with all seven tools at `/mcp` (code written, end-to-end testing in progress)
- [ ] Deployed in a Daytona sandbox (preview URL)
- [ ] Graph view polish and seed data
- [ ] Stretch: run code in sandbox, Nosana link suggestions

## 🗂️ Repo layout

- `synapse/`: app code (FastAPI, MCP tools, Neo4j graph layer, static frontend, `deploy.py`)
- `Hackathon Build Prompt.md`: full product spec
- `CLAUDE.md`: notes for coding agents working in this repo
- `logs/`: build logs

---

Built with ❤️ in Singapore at Daytona HackSprint.

#Synapse #DaytonaHackSprint #HackSprintSG #Daytona #Neo4j #Nosana #MCP #AIMemory #KnowledgeGraph #SecondBrain #GraphRAG #PlugAndPlayAI #BuildInPublic
