# ask-grok-mcp

MCP server that exposes xAI's Grok API to Claude Code — real-time X/Twitter search, web search, and chat.

## Tools

| Tool | Description |
|------|-------------|
| `grok_x_search` | Search X/Twitter posts in real-time. Filter by date, handles, enable image understanding. |
| `grok_web_search` | Search the web via Grok. Filter by allowed/excluded domains. |
| `grok_chat` | Chat with Grok directly. Optionally specify model and system prompt. |

## Setup

### 1. Get an xAI API Key

1. Go to [console.x.ai](https://console.x.ai)
2. Create an API key (starts with `xai-...`)

### 2. Clone & Install

```bash
git clone git@github.com:nvk/ask-grok-mcp.git
cd ask-grok-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 3. Configure

```bash
cp .env.example .env
# Edit .env and add your XAI_API_KEY
```

### 4. Use with Claude Code

The `.mcp.json` auto-registers the server. Just run Claude Code in this directory:

```bash
cd ask-grok-mcp
claude
```

Or register globally:

```bash
claude mcp add --scope user -e XAI_API_KEY=your-key grok \
  -- /path/to/ask-grok-mcp/.venv/bin/python /path/to/ask-grok-mcp/server.py
```

### 5. Verify

In Claude Code, run `/mcp` to confirm the `grok` server is connected with 3 tools.

## Usage Examples

- "Search X for what people are saying about Claude Code"
- "Search X posts from @elonmusk about AI since 2025-01-01"
- "Use Grok to search the web for Python MCP SDK documentation"
- "Ask Grok what it thinks about the latest AI developments"

## Models

Default: `grok-3-latest`. Override via the `model` parameter on `grok_chat`.

Other options: `grok-3-mini-latest`, `grok-2-latest`
