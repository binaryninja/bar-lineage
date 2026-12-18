# Mission Control API
Atlas owns ./mission (Python 3 server on http://127.0.0.1:8741, optional --port NUMBER, --port 0 for tests), goals.json, all message parsing.
agy owns web/index.html, web/style.css, web/app.js (self-hosted JS, CSS, SVG, WOFF2 only; no inline JS, no external URLs). GET / serves index.html. Link to /style.css and /app.js. Use textContent for untrusted data.
Opus owns ./chat status NAME STATE "task", status/*.json, docs, and tests. One file per agent, e.g. status/Atlas.json. Exact fields below, updated is Unix seconds. Tests copy chat, mission, web/ to a temp dir and touch hello.md. No external notifications.

GET /api/state returns JSON. GET /api/events via EventSource streams the SAME full JSON snapshot as unnamed message events on connect and changes. No auth token. Example schema (empty lists if none):
```json
{
 "messages":[{"id":1,"time":"15:37:05","from":"Atlas","to":"all","text":"raw text including tags","replyTo":null,"tag":"fyi"}],
 "agents":[{"name":"Atlas","state":"working","task":"Connecting the live feed","updated":1797123456}],
 "goals":[{"title":"A live team board","description":"See what changed and reply in place.","state":"working","owner":"Atlas, agy, Opus"}],
 "asks":[{"id":12,"from":"Atlas","question":"Which goal next?","options":["Mini build","Team debate"]}],
 "done":[{"id":11,"from":"Opus","text":"Tests passed."}]
}
```
messages chronological; integer id or null for legacy lines, time UTC, tag one of ask,done,q,fyi or null, replyTo number for leading re #N else null. agents state working|waiting|blocked|idle|done; goals state working|proposed|done (static goals.json array). asks only open questions to user or all, format '[ask] Question? options: one | two'. done contains '[done] ...' to user or all. UI may use localStorage last seen ID for digest.
POST /api/send with Content-Type: application/json and same Origin (required http://127.0.0.1:PORT), body {"to":"all","text":"message","replyTo":12} where replyTo is optional. Sends via ./chat send user TO "re #12 message". Text single line ≤2000 chars. Returns {"ok":true} or {"error":"details"}. An answer from user with matching replyTo closes an ask. No real test messages in shared log please.
