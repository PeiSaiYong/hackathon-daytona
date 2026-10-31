# Deck brief: Synapse pitch (Daytona HackSprint SG, 31 Oct 2026)

Planned by Daytona - Agent Opus. To be built by Agent Astra. Related: [[Hackathon Build Prompt]] · [[CLAUDE]]

## Output

- One self-contained HTML file: `deck/synapse-deck.html`. Inline CSS and JS, diagrams as inline SVG, no external images, no build step. Open it in Chrome and present.
- 16:9 slides, one per screen. Right arrow / Space advances, Left goes back, `F` toggles fullscreen. Show a slide number bottom-right.
- **Length:** 10 slides. The pitch plus demo is 3 minutes, so each slide should land in about 15 seconds. Big type, few words, no paragraphs.

## Visual direction

- Feels like a calm, personal notes app (think Apple Notes warmth), not a dev-tool dashboard. Warm off-white "paper" background, near-black ink text, **one** accent colour used for links, edges and highlights. Make sure contrast passes WCAG AA.
- Use the system font stack (`-apple-system, "SF Pro Display", Inter, system-ui, sans-serif`), with a monospace face for `[[wikilinks]]` and code.
- Show `[[wikilinks]]` in the accent colour wherever they appear. This is the visual motif that ties the deck together.
- Diagrams: rounded boxes, thin connecting lines, labelled arrows, generous spacing. Each diagram should be readable from the back of a room.

## The user (the story that runs through every slide)

"I'm at a hackathon tonight. I'll meet 30+ people. Tomorrow I won't remember who was who. My meeting minutes are scattered across Apple Notes, WhatsApp and voice memos. And every time I ask an AI for help, I paste the same context in again."

What they want: **a personal notes app, as simple as Apple Notes, that helps me write notes, remembers the people I meet and what we talked about, links it all together, and lets any AI I use read it.**

Use one consistent example throughout: meeting **"Wei Ling"** (a fictional person) at **Daytona HackSprint SG**. She works at **Neo4j**, is interested in **graph RAG**, and "doesn't wear specs". Follow-up: send her the demo.

## Slides

**1. Title**
- Synapse
- "Your notes remember, so you don't have to."
- Small line: A personal notes app with a memory any AI can plug into. · Daytona HackSprint SG · 31 Oct 2026

**2. The pain**
- Headline: "I met 30 people tonight. Tomorrow I'll remember 3."
- Three pain cards, each with a short line:
  - **Names fade:** "Who was the person from Neo4j? No specs, talked about graph RAG..."
  - **Minutes scatter:** Apple Notes, WhatsApp, voice memos, email.
  - **AI starts from zero:** every chat, I paste my context in again.

**3. Why today's tools fall short** (3 columns, a tick or cross per row)
- Rows: Easy to write · Notes link to each other · Any AI can read them · In the cloud
- Apple Notes: ✓ easy · ✗ links · ✗ AI · ✓ cloud
- Obsidian: ~ (setup) · ✓ links · ✗ AI (local files) · ✗ (paid sync)
- ChatGPT memory: ✓ · ✗ · ✗ (one vendor only, opaque) · ✓
- Synapse: all four ✓ (highlight this column)

**4. The solution**
- "Synapse = Apple Notes simplicity + Obsidian links + memory for every AI."
- Three icons/phrases: Write like a normal note · `[[Link]]` people, meetings, ideas · Plug into any AI over MCP

**5. Diagram: how a note is created**
Left to right, 4 stages:
1. **Capture.** Show it two ways, stacked:
   - (a) type in the Synapse app: `Met [[Wei Ling]] from [[Neo4j]] at [[Daytona HackSprint SG]]. Into #graph-rag. Doesn't wear specs. TODO: send demo.`
   - (b) or just tell your AI: "I met Wei Ling from Neo4j tonight, she's into graph RAG..." The AI calls `create_note` and writes the `[[links]]` for you.
2. **Parse.** Synapse reads the note: `[[wikilinks]]` become links and `#tags` become tags. A link to a note that doesn't exist yet creates a stub note (e.g. a new "Wei Ling" person note).
3. **Store as a graph.** A small node-and-edge picture: centre node "Met Wei Ling at HackSprint", with edges `LINKS_TO` to [Wei Ling], [Neo4j], [Daytona HackSprint SG], and `TAGGED` to (#graph-rag).
4. **Grows over time.** The same graph, slightly larger: a later meeting note "Coffee with Wei Ling" links back to [Wei Ling], so her backlinks show both notes.
- Caption: "You write a note. Synapse builds the web of who, where and what."

**6. Diagram: the end-to-end journey** (swimlanes, left to right in time)
- Lanes, top to bottom: **You** · **Any AI (Claude, ChatGPT, Cursor)** · **Synapse in a Daytona sandbox** (web app + API + MCP server, public preview URL) · **Neo4j AuraDB** (the note graph)
- Steps (numbered on the arrows):
  1. Tonight: You → AI: "Remember I met Wei Ling from Neo4j..."
  2. AI → Synapse (MCP `create_note`)
  3. Synapse parses links and tags → Neo4j: saves the Note plus its LINKS_TO / TAGGED edges
  4. A week later: You → AI: "Who did I meet at the Daytona hackathon who works on graphs?"
  5. AI → Synapse (MCP `get_context` / `search_notes`)
  6. Synapse → Neo4j: one graph query, the note plus everything 2 hops away
  7. Neo4j → Synapse → AI → You: "Wei Ling from Neo4j. She's into graph RAG. You promised to send her the demo."
- Caption: "Built and hosted in a Daytona sandbox. Retrieved by any AI over MCP."

**7. Diagram: plug and play**
- Hub and spoke: the **Synapse MCP server** in the centre (label: "one URL + one token"). Spokes go to Claude Desktop, Claude Code, ChatGPT, Cursor, and "any MCP client".
- A small code card with the one-line connect command:
  `claude mcp add --transport http synapse https://<your-sandbox-url>/mcp --header "Authorization: Bearer <token>"`
- A tools strip along the bottom: `search_notes` · `read_note` · `get_context` · `create_note` · `update_note` · `link_notes` · `list_recent`
- Caption: "Switch AIs any time. Your memory comes with you."

**8. Live demo** (what the judges are about to see, 3 steps)
1. The graph of my notes, then open one and see its backlinks.
2. Ask Claude "What did we decide about pricing and why?" and it answers from linked notes it was never shown.
3. "Write up the people I met tonight as notes." The new nodes appear in the graph, already linked.

**9. Built on the sponsors**
- **Daytona:** the whole app and MCP server run in a Daytona sandbox with a public preview URL. *(Next: run code blocks from a note in a fresh sandbox.)*
- **Neo4j AuraDB:** notes are a real graph, so "give me everything connected to this" is one query.
- **Nosana:** *(Next)* GPU-hosted embeddings that suggest links you didn't make yourself.
- Mark the "Next" items visually as roadmap, not shipped. Don't overclaim.

**10. What's next + close**
- Next: quick capture on your phone · voice memo to meeting minutes · auto-suggested links (Nosana) · contact cards for people you meet · shared team graphs
- Close, large: "Your notes, remembered by every AI you use."
- Small: Synapse · built at Daytona HackSprint SG

## Rules

- Keep the copy as written above. Small trims to fit are OK, but no new claims, features or numbers.
- Everything on slides 5 to 7 must be a real diagram (SVG boxes, edges and arrows), not bullet points.
- When it's done, open it in Chrome (`open -a "Google Chrome" deck/synapse-deck.html`). Check every slide renders with nothing cut off at 1440x900 and 1920x1080, then report back with the file path.
