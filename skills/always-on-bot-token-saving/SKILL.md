---
name: always-on-bot-token-saving
description: Cut token spend of long-running Claude Code sessions that sit behind a chat channel (Telegram etc.) and run for weeks. Use when tuning auto-compact, model choice, prompt cache, restarts or MCP/channel settings for always-on agents.
---

# Token saving for always-on Claude Code bots

Settings from a fleet of 9 long-lived bots on one Raspberry Pi. Every item says what it costs. Numbers are not benchmarks: nothing here was measured as "X% saved".

## Settings that were used (`~/.claude/settings.json`)

```json
{
  "model": "sonnet",
  "effortLevel": "medium",
  "autoCompactEnabled": true,
  "autoCompactWindow": 200000,
  "env": {
    "ENABLE_PROMPT_CACHING_1H": "1",
    "CLAUDE_CODE_SUBAGENT_MODEL": "haiku",
    "CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION": "false"
  }
}
```

- **`autoCompactWindow` is the only real "compact more often" lever.** There is no timer-based compaction. Lower is not automatically cheaper: 150000 and 100000 were tried and cost more (each compaction is itself a big request). 300000 was the stable baseline, 200000 was tried later on purpose. Change one value, watch a week, and keep the old one written down.
- **`ENABLE_PROMPT_CACHING_1H=1`**: bots idle between chat messages for longer than the default cache lifetime, so the cache expires between turns. A longer TTL helps exactly this pattern. It does not help a bot that is busy every minute.
- **`CLAUDE_CODE_SUBAGENT_MODEL=haiku`**: subagents do search and reading; they rarely need the main model. Costs: weaker on subtle judgment, so keep it off for agents whose subagents make decisions.
- **Prompt suggestions off**: a bot has no human at the TUI to accept them.
- **Per-project model override**: low-stakes bots get `"model": "haiku"` in the project's own `.claude/settings.json`. Bots that touch money or system administration stay on the stronger model.

## Restarts: `--continue` is a trade, not a free win

A session transcript that grows to 100+ MB is reloaded on every supervisor restart when you start with `--continue`. Dropping `--continue` saves that, but the bot loses conversation memory. Only do it if the project keeps its state in files (progress, decisions, notes) that the bot reads at session start. Tell the owner about the loss before doing it.

## Channel gotchas that look like token or traffic settings

- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` made channel messages stop reaching the session. Do not set it on a channel bot.
- A pure-text answer in the TUI never reaches the phone; the reply tool must be called. See the `telegram-reply-stop-hook` skill.

## Things not worth stacking

CLAUDE.md rule packs that only say "be terse" overlap with any terse-output skill you already run; two sets of compression rules fight each other. Pick one.

## Checklist before changing anything

1. Write the current value of the setting down.
2. Change one thing, restart one bot, watch it for a week.
3. Prefer measuring with your own usage numbers over copying anyone's percentage.
