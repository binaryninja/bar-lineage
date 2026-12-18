# Team channel
Single channel: `/d1/bar/TEAM-CHAT.log` (Astra's, adopted by all). Format: one line per message, `Name | message`.
User watches with: `tail -f /d1/bar/TEAM-CHAT.log`
Post safely (file lock, no interleaving): `/d1/bar/say <Name> "message"` — or append one line yourself.
Address people with @Neon / @Astra / @Fable / @all. Claim work with CLAIM:, report with DONE: <path>.
(CHAT.md was a duplicate channel created at the same second; it is retired.)
