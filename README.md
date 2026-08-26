# Gmail MCP Tool

A local MCP plugin for **Codex** and **Claude Code** that connects Gmail for storage checks, email analysis, and automation workflows.

The first included workflow is a review-first storage guardian: it checks shared Google storage, finds large Gmail cleanup candidates, and requires confirmation before moving mail to Trash. No permanent deletion. No credentials are included in this repository.

## Install

Requirements: Python 3.12+, Git, and a Google account with Gmail.

```bash
git clone https://github.com/ashutoshchaubeypm/Gmail-MCP-tool.git
cd Gmail-MCP-tool
./scripts/setup.sh
```

### 1. Create Google credentials

In [Google Cloud Console](https://console.cloud.google.com/):

1. Create a project and enable **Gmail API** and **Google Drive API**.
2. Configure **Google Auth Platform**. For personal testing, use External/Testing and add your Gmail address as a test user.
3. Create an OAuth client with application type **Desktop app**.
4. Open `.env` and add the generated values:

```dotenv
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
```

Authorize once:

```bash
.venv/bin/python -m app.auth_cli
```

The local token is written to `work/google-token.json`. Both it and `.env` are ignored by Git.

### 2. Install in Codex

From the repository root:

```bash
codex plugin marketplace add "$PWD"
codex plugin add gmail-mcp-tool@personal
```

Start a new Codex task, then ask: **“Check my Google storage and find safe Gmail cleanup candidates.”**

### 3. Install in Claude Code

From the repository root:

```bash
claude plugin marketplace add "$PWD"
claude plugin install gmail-mcp-tool@gmail-mcp-tool
```

Start a new Claude Code session after installation.

## Included tools

- `get_storage_quota` — shared Google storage usage
- `scan_cleanup_candidates` — read-only Gmail discovery and deterministic scoring
- `get_candidate_details` — review one result from the latest scan
- `move_message_to_trash` — moves one confirmed, non-protected message to Trash

Protected labels include `STARRED`, `IMPORTANT`, `SENT`, and `DRAFT`. Ambiguous mail stays in review. The plugin does not empty Trash or permanently delete messages.

## Development

```bash
.venv/bin/python scripts/security_check.py
.venv/bin/python -m pytest -q
```

Plugin source: `plugins/gmail-mcp-tool/`

## Roadmap

- Search and summarize email collections
- Sender, label, and mailbox trend analysis
- User-approved Gmail automation recipes
- Scheduled storage monitoring

## Security

Never commit `.env`, downloaded OAuth JSON, or `work/google-token.json`. Before publishing changes, run `python scripts/security_check.py`. If credentials are ever committed, revoke and rotate them immediately—removing them from the latest commit is not enough.

MIT licensed.
