"""Load the fictional Atlas demo vault. Run with: python seed.py.

Safe to rerun: updates only these named demo notes, never deletes other notes.
Matching demo titles are replaced, so use a development database.
"""

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

import graph


NOTES = {
    "Project Atlas": """# Project Atlas
Atlas helps small teams keep decisions, customer evidence and project plans connected.

Start with [[Pricing decision]], [[Q4 roadmap]] and [[Customer interview: Mei]].
The product story lives in [[Product principles]]; delivery lives in [[Engineering architecture]].

#atlas #strategy""",
    "Pricing decision": """# Pricing decision
Decision: offer a free personal tier and charge S$12 per editor per month for the Team plan.
Readers stay free. Run a 30-day team trial; do not charge per AI query.

Why: [[Customer interview: Mei]] showed that per-seat reader charges discourage sharing.
[[Customer interview: Ravi]] asked for predictable bills rather than usage credits.
[[Competitor research]] puts this between basic notes and enterprise knowledge platforms.

Revisit after [[Pilot success metrics]] and ship the billing experiment in [[Q4 roadmap]].
#atlas #pricing #decision""",
    "Customer interview: Mei": """# Customer interview: Mei
Fictional interview: Mei runs operations at an eight-person design studio.
She repeats project background whenever she switches AI tools. Only three teammates write,
but everyone needs to read decisions. Her budget is around S$40 a month for the team.

Implications: free readers in [[Pricing decision]], linked context in [[Product principles]],
and a studio pilot in [[Pilot programme]]. Related evidence: [[Customer interview: Ravi]].
#research #customer #design""",
    "Customer interview: Ravi": """# Customer interview: Ravi
Fictional interview: Ravi leads a five-person software consultancy.
He wants the same context in coding and research assistants, predictable monthly costs,
and a clear record of what an AI changed. Usage credits make project estimates harder.

Feeds [[Pricing decision]], [[MCP integration]] and [[Security checklist]].
Recruit his team through [[Pilot programme]].
#research #customer #engineering""",
    "Q4 roadmap": """# Q4 roadmap
1. October: linked notes, backlinks, graph navigation and [[MCP integration]].
2. November: [[Pilot programme]] with three teams; measure [[Pilot success metrics]].
3. December: test [[Pricing decision]] and turn findings into [[Launch plan]].

Delivery risks and dependencies: [[Engineering architecture]] and [[Security checklist]].
Today's milestone: [[Hackathon demo]].
#atlas #roadmap""",
    "Product principles": """# Product principles
- Context should travel with the user, not be trapped in one AI.
- Markdown is the source of truth; links are explicit and inspectable.
- An AI should write useful knowledge back, not just consume it.

Grounded in [[Customer interview: Mei]] and [[Customer interview: Ravi]].
Implemented through [[Engineering architecture]] and [[MCP integration]].
#product #principles""",
    "Engineering architecture": """# Engineering architecture
One FastAPI process serves a static editor, REST endpoints and a streamable HTTP MCP server.
Neo4j stores Note nodes, LINKS_TO edges and TAGGED relationships. Saving markdown rebuilds
outgoing links; missing targets become empty notes. No frontend build step is needed.

[[Daytona deployment]] hosts the process. [[MCP integration]] exposes graph context to AI.
Before sharing a URL, follow [[Security checklist]]. Scope comes from [[Product principles]].
#engineering #architecture #neo4j""",
    "MCP integration": """# MCP integration
Expose search_notes, read_note, get_context, create_note, update_note, link_notes and list_recent.
The key action is get_context with depth 2: return the note AND its connected evidence.
Individual notes are resources at note://{title}.

Demo question: What did we decide about pricing and why? Start at [[Pricing decision]].
Use bearer authentication from [[Security checklist]] and host via [[Daytona deployment]].
See [[Hackathon demo]] for the write-back moment.
#engineering #mcp #ai""",
    "Daytona deployment": """# Daytona deployment
Run the notes application inside a Daytona sandbox and share its preview URL.
The hosted app needs a cloud-reachable Neo4j database; localhost on the laptop is not
reachable from a remote sandbox. Keep credentials in environment variables, not notes.

Application design: [[Engineering architecture]]. Access policy: [[Security checklist]].
Validate both the editor and [[MCP integration]] before [[Hackathon demo]].
#engineering #daytona #deployment""",
    "Security checklist": """# Security checklist
Use a bearer token for API writes and all MCP requests. Keep secrets out of commits,
notes and screenshots. Rotate demo credentials before real use.

MVP limitation: note reads are public; seed fictional data only. This is not a private
production vault yet. Revisit read authorization before [[Pilot programme]].
Applies to [[Daytona deployment]], [[MCP integration]] and [[Engineering architecture]].
#security #checklist""",
    "Competitor research": """# Competitor research
Fictional discovery summary: local markdown tools offer ownership and links; cloud workspaces
offer collaboration; standalone chat tools often lack durable cross-tool context.
Atlas focuses on a portable linked knowledge graph, not a full project-management suite.

The gap informs [[Product principles]] and the simple Team plan in [[Pricing decision]].
Turn this positioning into [[Launch plan]].
#research #market""",
    "Pilot programme": """# Pilot programme
Invite three small teams for a four-week fictional pilot: a studio, a consultancy and a lab.
Start with ten notes per team and connect two AI clients. Do not import sensitive data yet.

Recruit via [[Customer interview: Mei]] and [[Customer interview: Ravi]].
Track [[Pilot success metrics]], respect [[Security checklist]], then revisit [[Pricing decision]].
#pilot #customers""",
    "Pilot success metrics": """# Pilot success metrics
Targets: first useful context retrieval within five minutes, three linked AI write-backs
per team per week, and half as much time spent re-pasting background.
Interview users weekly; count useful outcomes, not raw tool calls.

Measured during [[Pilot programme]]; report progress in [[Q4 roadmap]].
Evidence gates the paid rollout in [[Pricing decision]] and [[Launch plan]].
#metrics #pilot""",
    "Launch plan": """# Launch plan
Lead with the pain: stop re-explaining your work to every AI. Show a graph, ask a question
that needs several notes, then write the answer back into the same linked vault.

Use [[Hackathon demo]] as the short walkthrough. Support claims with [[Pilot success metrics]],
explain [[Pricing decision]], and distinguish us using [[Competitor research]].
#launch #marketing""",
    "Hackathon demo": """# Hackathon demo
Three minutes: show the graph; open [[Pricing decision]] and its backlinks; ask an AI why
we chose that price. It should use get_context and cite [[Customer interview: Mei]] and
[[Customer interview: Ravi]], rather than guessing from one isolated note.

Then ask the AI to create today's hackathon recap linked to [[Q4 roadmap]]. Reopen the graph
to see the new node. Close: cloud on Daytona, graph in Neo4j, any AI through MCP.

Connection setup: [[MCP integration]] and [[Daytona deployment]]. Next milestone: [[Launch plan]].
#demo #hackathon #atlas""",
}


def main():
    try:
        graph.ensure_schema()
        for title, body in NOTES.items():
            graph.save_note(title, body)
        data = graph.graph_data()
        titles = set(NOTES)
        nodes = [node for node in data["nodes"] if node["id"] in titles]
        links = [link for link in data["links"] if link["source"] in titles and link["target"] in titles]
        print(f"Seeded {len(nodes)} demo notes and {len(links)} demo links (other notes preserved).")
    finally:
        graph.close_driver()


if __name__ == "__main__":
    main()
