# Daytona vault: Synapse (Daytona HackSprint Singapore, 31 Oct 2026)

This vault holds the hackathon project **Synapse**: a cloud notes app with `[[wikilinks]]`, backlinks and a graph view, plus an MCP server so any AI (Claude, ChatGPT, Cursor) can read the notes with their linked context and write new notes back.

- Full spec: [[Hackathon Build Prompt]]. It's the source of truth for scope, stack, MCP tools, phases and the demo script.
- Conversation logs: `logs/`, one file per day.

## Hackathon facts

- Event: Daytona HackSprint Singapore, SWITCH Edition, at SMU. https://luma.com/daytonasg1031
- **Hacking ends at 6:30 PM SGT**, followed by a 3-minute live demo per team.
- Judging: completeness (a working MVP), innovation, real-life problem, sponsor usage (Daytona, Neo4j, Nosana).

## Layout

- `synapse/`: all app code (FastAPI + MCP + static frontend + `deploy.py` + `seed.py`).
- `Hackathon Build Prompt.md`: the spec.
- `logs/`: dated conversation logs.

## Environment (this Mac)

- The Daytona CLI is installed with Homebrew (v0.227.0). Run `daytona login` before deploying.
- System `python3` is 3.9, which is too old. Use Homebrew `python3.14`.
- **This folder syncs to iCloud and is an Obsidian vault.** Keep the virtualenv outside it, at `~/.venvs/synapse`. Never create `venv/`, `node_modules/` or other bulky build folders in here.
- Secrets live only in `synapse/.env`, which is git-ignored and never committed, printed or pasted into chat: `DAYTONA_API_KEY`, `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `SYNAPSE_TOKEN`. `synapse/.env.example` lists the names with no values.

## Agents working here (Harness chats in this project)

- **Daytona - Agent Opus** (Claude Opus): planning, spec, review, coordination.
- **Daytone - Agent Mimo** (mimo-v2.6-pro): the main builder of `synapse/`.
- Before editing a file another agent may be working on, re-read it first. Report blockers in one line instead of working around them silently.

## Working rules

- Ship the demo path first (see the spec's phases). Stretch goals come only after phases 1 to 4 run end to end.
- After each phase, update this file's **Status** section and append a line to today's log.

## Status

- [x] Daytona CLI installed
- [ ] Daytona coupon redeemed, API key created, `daytona login` (user)
- [ ] Neo4j AuraDB Free instance created, credentials in `synapse/.env` (user)
- [ ] Phase 1: core CRUD + wikilinks + editor
- [ ] Phase 2: MCP server at `/mcp`
- [ ] Phase 3: deployed in a Daytona sandbox (preview URL)
- [ ] Phase 4: graph view + seed data
- [ ] Phase 5: stretch (run code in sandbox / Nosana link suggestions)
