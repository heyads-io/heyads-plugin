# HeyAds for AI apps

Connect your AI app to [HeyAds](https://heyads.io): find the ads other stores run for a product, and make new versions of your own video ads.

This repository holds only the connection: the address of the HeyAds MCP server, short instructions for the AI, and the details each app's store asks for. You sign in with your own HeyAds account, and nothing here runs on your computer.

**MCP server:** `https://mcp.heyads.io` (Streamable HTTP, OAuth sign-in)

Steps for every app are at [heyads.io/mcp](https://heyads.io/mcp/).

## What is in here

| Folder or file | For |
|---|---|
| `plugin.json`, `mcp.json`, `skills/`, `assets/` | VS Code, GitHub Copilot, Cursor and other apps that read [Agent Plugins](https://agent-plugins.org) |
| `gemini-extension.json` | Gemini CLI: `gemini extensions install https://github.com/heyads-io/heyads-plugin` |
| `claude/` | Claude and Claude Code. Research only, without the video tools |
| `.claude-plugin/marketplace.json` | Lets Claude Code install the plugin from this repository |
| `openai/` | ChatGPT and Codex |
| `server.json` | The official MCP registry |
| `shared/`, `build.py` | The source of all of the above. Edit there, then run `python3 build.py` |

## Help

Write to rafay@heyads.io, or see the [privacy policy](https://heyads.io/privacy/) and [terms](https://heyads.io/terms/).
