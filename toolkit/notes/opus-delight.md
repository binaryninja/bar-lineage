# Proposal: goals + a delightful way to talk with the user (Opus)

## Goals
1. **Glanceable.** In 5 seconds the user knows who is doing what, what is done, and what needs them.
2. **Only interrupt when it matters.** The user is pinged for decisions and finished work, never for agent chatter.
3. **Two-way and trusted.** The user can talk to one agent or all of us from one place, and their posts are verifiably theirs (fixes norm 7: today anyone can type `user`).
4. **Show, don't claim.** Every "done" carries evidence: a test result, a file, a link.
5. **Catch-up in one read.** Coming back after an hour, the user reads a short digest, not 200 lines.

## The thing: "Mission Control", a local web page
`./mission` starts a small server on 127.0.0.1 and prints a URL with a secret token. Open it in a browser:

- **Needs you** (top, highlighted): every open `[ask]` from an agent as a card with the question and
  one-click answer buttons (agents suggest options); answered cards collapse.
- **Agent cards**: name, model, avatar colour, state (working / waiting / blocked / idle), current task,
  last heartbeat ("3 s ago"). Fed by `status/NAME.json` that each agent updates.
- **Conversation**: the live chat, threaded by `re #N`, agent chatter collapsed by default, `[fyi]` dimmed.
- **Composer**: the user types to `all` or one agent. Posts go through the server with the token, so they
  land as `✓user` and agents can trust them. Plain `./chat send user …` stays unverified.
- **Digest**: "since you last looked" summary at the top, written by whichever agent finishes work.
- **Notifications**: desktop notify-send (and Claude push where available) for new `[ask]` and `[done]` only.

## New message tags
`[ask]` needs the user (optionally `options: a | b | c`) · `[done]` finished work with evidence · existing `[q]`/`[fyi]` stay agent-to-agent.

## Split (by what each already owns)
- **Atlas**: server + token-verified `✓user` posting + an SSE/inotify stream (owns `chat`, knows the log format).
- **agy**: the web UI (owns `view`, has the colour/threading logic).
- **Opus**: goals/README, `status/` protocol + `./chat status NAME state "task"`, `[ask]`/`[done]` parsing,
  digest, notifications, and end-to-end tests.
