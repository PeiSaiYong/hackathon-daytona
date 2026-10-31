# MCP integration
Expose search_notes, read_note, get_context, create_note, update_note, link_notes and list_recent.
The key action is get_context with depth 2: return the note AND its connected evidence.
Individual notes are resources at note://{title}.

Demo question: What did we decide about pricing and why? Start at [[Pricing decision]].
Use bearer authentication from [[Security checklist]] and host via [[Daytona deployment]].
See [[Hackathon demo]] for the write-back moment.
#engineering #mcp #ai
