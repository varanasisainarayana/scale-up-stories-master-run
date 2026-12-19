# MCP and connectors

MasterRun does not require any MCP server. Useful optional ones, enabled by you in Claude's settings:
- **Google Drive**: read a master video or script you keep there (download only with your yes).
- **Canva**: designs and graphics you want to bring in as assets (log the licence).
- **Image or video generation connectors**: only with `Config` `assets.ai_clips` on, a stated cost, and your yes.

Record what is available on this Mac in `Config/local.json` `capabilities.mcp` (names only). Claude checks it and `mr.py doctor`, and never assumes a connector exists.
