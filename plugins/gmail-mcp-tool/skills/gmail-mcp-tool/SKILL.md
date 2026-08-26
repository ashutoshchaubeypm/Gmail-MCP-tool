---
name: gmail-mcp-tool
description: Use local Gmail tools for shared Google storage checks, safe cleanup analysis, and extensible email workflows. Use when the user asks about Gmail or Google storage, mailbox analysis, cleanup, large messages, or Gmail automations.
---

# Gmail MCP Tool

Use the plugin tools as a conversational, review-first Gmail cleanup workflow.

## Workflow

1. Call `get_storage_quota` when the user asks about capacity, usage, or free space.
2. Call `scan_cleanup_candidates` when the user asks what can be cleaned. Scanning is read-only.
3. Summarize candidates with subject, sender, size, decision, and deterministic reasons. Do not describe a candidate as safe when its decision is `review` or `protected`.
4. Never action a `protected` candidate.
5. Before any move, identify the exact message and ask the user to explicitly confirm moving it to Gmail Trash.
6. Call `move_message_to_trash` with `confirmed=true` only after that confirmation. Moving to Trash is reversible and is not permanent deletion.

Do not batch actions, invent message IDs, or treat silence as approval. If a candidate is ambiguous, keep it in review. Never promise that the plugin runs continuously; monitoring requires a separate scheduled invocation.
