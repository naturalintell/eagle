# Eagle in an MCP client

Each file here works as it is once Eagle is in `~/.eagle` (see [docs/USE.md](../../../docs/USE.md)). It goes through `/bin/sh` because
most clients do not know what `~` means. If a client has other servers already, add the entry `eagle` to its list.

| Client | Do this |
| --- | --- |
| Claude Code | `claude mcp add --scope user eagle -- ~/.eagle/bin/eagle-law mcp` |
| Claude Desktop | Put [`mcp-servers.json`](mcp-servers.json) into `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Cursor | Put [`mcp-servers.json`](mcp-servers.json) into `~/.cursor/mcp.json`, or `.cursor/mcp.json` in a project |
| Windsurf | Put [`mcp-servers.json`](mcp-servers.json) into `~/.codeium/windsurf/mcp_config.json` |
| Gemini CLI | Put [`mcp-servers.json`](mcp-servers.json) into `~/.gemini/settings.json` |
| VS Code | Put [`vscode.json`](vscode.json) into `.vscode/mcp.json` |
| Codex | Add [`codex.toml`](codex.toml) to `~/.codex/config.toml` |

Tested with Claude Code and Codex. The other files follow the documented form of each client.

The skill beside this folder tells an agent how to use the tools. For Claude Code, copy it once:

```bash
mkdir -p ~/.claude/skills && cp -R ~/.eagle/skills/eagle-law ~/.claude/skills/
```

Other tools read `AGENTS.md`: copy the text of `SKILL.md` below its first lines into yours.
