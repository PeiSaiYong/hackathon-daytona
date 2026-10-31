# Engineering architecture
One FastAPI process serves a static editor, REST endpoints and a streamable HTTP MCP server.
Neo4j stores Note nodes, LINKS_TO edges and TAGGED relationships. Saving markdown rebuilds
outgoing links; missing targets become empty notes. No frontend build step is needed.

[[Daytona deployment]] hosts the process. [[MCP integration]] exposes graph context to AI.
Before sharing a URL, follow [[Security checklist]]. Scope comes from [[Product principles]].
#engineering #architecture #neo4j
