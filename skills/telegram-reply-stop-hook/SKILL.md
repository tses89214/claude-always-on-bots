---
name: telegram-reply-stop-hook
description: Stop hook that forces a Claude Code session driven by a Telegram (or any channel) MCP to call the reply tool before ending a turn. Use when a bot answers in the terminal but the user's phone never gets the message.
---

# Telegram reply Stop hook

Problem: a channel message arrives as a user turn. The model may write its answer as plain text; that only lands in the TUI, never in the chat. Memory notes and CLAUDE.md reminders failed repeatedly, so enforce it mechanically.

## Install

1. Copy `check-telegram-reply.py` to `~/.claude/hooks/`.
2. Add to `~/.claude/settings.json`:

```json
{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/check-telegram-reply.py"}]}]}}
```

3. If your reply tool or channel tag differs, set `REPLY_TOOLS` (comma separated) and `CHANNEL_TAG` in the hook's environment.
4. Run `python3 test_hook.py` next to it.

## Design decisions

- **Batch semantics.** Several messages that queue up while a reply is in progress are satisfied by any reply after the last one. A strict one-reply-per-message counter was tried and reverted: one reply legitimately covers a burst, the counter builds unpaid debt and then false-blocks every later turn.
- **`startswith`, not `in`, for the channel tag.** A CLAUDE.md or cron prompt that merely quotes the tag must not make a headless run look like a chat turn.
- **`stop_hook_active` means stop blocking.** Never loop.
- **Fail open.** Unreadable transcript or bad input lets the turn end; a broken hook must not trap a session.
- The hook only checks that a reply call happened, not that every message's content was answered. That stays the model's job.

## Optional extension (not included)

The author's production version also pushes the model's last unsent text to the chat directly via the Bot API when a reply is missing, to avoid the retry delay. It needs the bot token on disk and a project-to-state-dir map, so it is left out of this generic version.
