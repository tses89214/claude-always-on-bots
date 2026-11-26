#!/usr/bin/env python3
"""Stop hook: refuse to end a turn that began with a Telegram channel message
until the model called the reply tool after the latest message.

Batch semantics on purpose: a run of consecutive channel messages is satisfied
by ANY reply call after the last one. A strict 1 reply per message counter
accumulates debt when one reply covers a burst, then false-blocks every later turn.
"""
import json, os, sys

REPLY_TOOLS = set(os.environ.get("REPLY_TOOLS", "mcp__telegram-webhook__reply").split(","))
CHANNEL_TAG = os.environ.get("CHANNEL_TAG", '<channel source="telegram-webhook"')


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def needs_reply(lines):
    pending = False
    for line in lines:
        try:
            msg = json.loads(line).get("message") or {}
        except json.JSONDecodeError:
            continue
        content = msg.get("content")
        if msg.get("role") == "user":
            # startswith, not `in`: a CLAUDE.md or prompt that merely quotes the tag
            # must not make a headless cron session look like a channel turn.
            if text_of(content).lstrip().startswith(CHANNEL_TAG):
                pending = True
        elif msg.get("role") == "assistant" and pending and isinstance(content, list):
            if any(b.get("type") == "tool_use" and b.get("name") in REPLY_TOOLS for b in content if isinstance(b, dict)):
                pending = False
    return pending


def main():
    try:
        data = json.load(sys.stdin)
        if data.get("stop_hook_active"):  # already blocked once this cycle: never loop forever
            return
        with open(data["transcript_path"]) as f:
            lines = f.readlines()
    except Exception:
        return  # fail open: a broken hook must not trap the session
    if needs_reply(lines):
        print(json.dumps({"decision": "block", "reason": "The latest Telegram message has no reply yet. Call the reply tool with its chat_id before ending the turn."}))


main()
