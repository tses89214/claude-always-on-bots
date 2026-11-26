"""Run: python3 test_hook.py   (no framework; asserts fail loudly)"""
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-telegram-reply.py")
TAG = '<channel source="telegram-webhook" chat_id="1" message_id="1" user="1">\nhi\n</channel>'
user = lambda t: {"message": {"role": "user", "content": t}}
reply = {"message": {"role": "assistant", "content": [{"type": "tool_use", "name": "mcp__telegram-webhook__reply"}]}}
text = {"message": {"role": "assistant", "content": [{"type": "text", "text": "done"}]}}


def blocked(entries, **extra):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.write("\n".join(json.dumps(e) for e in entries))
    out = subprocess.run([sys.executable, HOOK], input=json.dumps({"transcript_path": f.name, **extra}), capture_output=True, text=True).stdout
    os.unlink(f.name)
    return "block" in out


assert blocked([user(TAG), text]), "plain-text ending must block"
assert not blocked([user(TAG), reply]), "reply tool call must pass"
assert not blocked([user(TAG), user(TAG), reply]), "one reply covers a burst (batch semantics)"
assert blocked([user(TAG), reply, user(TAG), text]), "a new message after the reply needs its own reply"
assert not blocked([user("normal prompt"), text]), "non-channel turn must pass"
assert not blocked([user("see the tag " + TAG), text]), "quoted tag mid-text must not count"
assert not blocked([user(TAG), text], stop_hook_active=True), "must not loop"
assert not blocked([]), "empty transcript fails open"
print("ok")
