---
name: gmail-mcp-tool
description: Monitor shared Google storage and recover Gmail space with size-based discovery, deterministic safety rules, and review-before-trash controls. Use for storage quota, low-space warnings, large-email cleanup, recovery estimates, and safe Gmail cleanup—not general inbox reading, summaries, or replies.
---

# Gmail Storage & Cleanup MCP

Use these tools as a focused storage guardian. Prefer a general Gmail plugin for inbox search, thread summaries, drafting, forwarding, and everyday mailbox organization.

## Workflow

1. Call `get_storage_quota` when the user asks about capacity, usage, or free space.
2. Call `scan_cleanup_candidates` when the user asks what can be cleaned. Scanning is read-only.
3. Summarize candidates with subject, sender, estimated size, decision, and deterministic reasons. Do not describe a candidate as safe when its decision is `review` or `protected`.
4. Never action a `protected` candidate.
5. Before any move, identify the exact message and ask the user to explicitly confirm moving it to Gmail Trash.
6. Call `move_message_to_trash` with `confirmed=true` only after that confirmation. Moving to Trash is reversible and is not permanent deletion.

Do not batch actions, invent message IDs, or treat silence as approval. If a candidate is ambiguous, keep it in review. Never promise that the plugin runs continuously; monitoring requires a separate scheduled invocation.
