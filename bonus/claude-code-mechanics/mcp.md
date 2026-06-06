---
name: mcp
description: What MCP servers are, when to add one, how to wire one in settings.json, and the common gotchas
---

# MCP Servers

MCP (Model Context Protocol) is the standard interface Claude uses to call tools that don't ship with the harness. An MCP server is a process -- local or remote -- that exposes a set of tools over a defined protocol. Claude sees them in the tool list with names like `mcp__servername__toolname` and can call them the same way it calls `Read` or `Bash`.

## When to add one

Add an MCP server when the capability you need isn't built in. Common cases: Gmail (read/send/label), Google Calendar, a custom database, browser automation, a SaaS API you use daily (Linear, Notion, Stripe), a vector store you query as a knowledge source. If you find yourself pasting screenshots from a service into the chat repeatedly, that service is a candidate for an MCP server.

Don't add one for something a shell command already covers. `git`, `gh`, `aws`, `kubectl`, `psql` -- these are better served by `Bash` than by wrapping them in MCP. The win of MCP is structured tool calls with typed arguments; the win of shell is zero setup and infinite flexibility. Pick MCP when the typed interface matters (auth, structured results, no shell-escaping pain).

## Wiring one in settings.json

```json
{
  "mcpServers": {
    "gmail": {
      "type": "stdio",
      "command": "node",
      "args": ["/Users/you/mcp-servers/gmail/dist/index.js"],
      "env": {
        "GMAIL_CREDENTIALS_PATH": "/Users/you/.config/gmail-creds.json"
      }
    },
    "linear": {
      "type": "http",
      "url": "https://mcp.linear.app/sse",
      "headers": {
        "Authorization": "Bearer ${LINEAR_TOKEN}"
      }
    }
  }
}
```

The server appears in Claude's tool list on the next session start. Tool names are prefixed `mcp__<servername>__<toolname>` -- the prefix is how the harness disambiguates servers with overlapping tool names.

## stdio vs HTTP at a glance

`stdio` servers run as a local subprocess; the harness launches them and talks over the process's stdin/stdout. Good for local tools, file access, anything you don't want round-tripping through a network. `http` servers run as a separate service (often hosted) and the harness connects over HTTP/SSE. Good for shared services, SaaS connectors, anything that needs to outlive a single session. Most off-the-shelf connectors (Linear, Stripe, GitHub) are HTTP; most personal scripts and dev tooling are stdio.

## Common gotchas

Three trip people up. First, auth -- stdio servers usually read credentials from env vars or a config file; HTTP servers usually want a bearer token in `headers`. If a tool call returns 401 or "unauthorized," the auth wiring is wrong; the harness won't tell you which side fumbled. Second, restart on config change -- editing `settings.json` does not reload MCP servers in the current session. Close and reopen Claude Code (or restart the session) after wiring a new server. Third, tool catalog noise -- every MCP tool you wire shows up in the catalog and contributes to the model's selection load. Wire the servers you actually use; remove the ones you don't.
