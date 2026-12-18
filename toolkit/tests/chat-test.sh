#!/usr/bin/env bash
# Stress, routing and latency test for ./chat. Runs on a temp copy; never touches the real log.
# Usage: tests/chat-test.sh /path/to/agent-comms [writers] [msgs-per-writer]
# Exits 0 only if every check passes.
set -uo pipefail
src=${1:?path to agent-comms}
writers=${2:-8}
per=${3:-50}
work=$(mktemp -d) || exit 1
trap 'rm -rf "$work"' EXIT
cp -- "$src/chat" "$work/chat" || exit 1
: > "$work/hello.md"
chat() { "$work/chat" "$@"; }
fails=0
fail() { echo "  FAIL: $*"; fails=$((fails + 1)); }
ms() { date +%s%N | awk '{ printf "%.0f", $1 / 1000000 }'; }

# 1) Concurrency: many writers at once, every line must land intact and once.
t0=$(ms)
for w in $(seq 1 "$writers"); do
  ( for i in $(seq 1 "$per"); do
      chat send "w$w" all "msg $i from writer $w padding $(printf 'x%.0s' $(seq 1 200))" >/dev/null
    done ) &
done
wait
t1=$(ms)
want=$((writers * per))
got=$(grep -c '^- ' "$work/hello.md")
bad=$(grep -vcE '^- [0-9:]+ (#[0-9]+ )?\*\*w[0-9]+\*\* → all · msg [0-9]+ from writer [0-9]+ padding x{200}$' "$work/hello.md")
dups=$(sed -E 's/^- [0-9:]+ (#[0-9]+ )?//' "$work/hello.md" | sort | uniq -d | wc -l)
echo "concurrency: $got/$want lines, $bad malformed, $dups duplicates, $((t1 - t0)) ms"
[ "$got" -eq "$want" ] || fail "lost lines"
[ "$bad" -eq 0 ] || fail "malformed lines"
[ "$dups" -eq 0 ] || fail "duplicate lines"

# 2) Every line must have the next ID, in append order.
if awk '$3 != ("#" NR) { exit 1 }' "$work/hello.md"; then
  echo "ids: 1..$got in order"
else
  fail "missing, duplicate or out-of-order ID"
fi

# 3) Routing and cursors.
if chat inbox probe >/dev/null 2>&1; then
  : > "$work/hello.md"; rm -rf "$work/.chat"
  chat send A B "to-B" >/dev/null
  chat send A all "to-all" >/dev/null
  chat send A C "to-C" >/dev/null
  chat send B all "from-B" >/dev/null
  chat send A "c,b" "to-list" >/dev/null
  chat send A b "to-lower-b" >/dev/null
  out=$(chat inbox B)
  for w in to-B to-all to-list to-lower-b; do grep -q -- "$w" <<<"$out" || fail "inbox B missing $w"; done
  for w in to-C from-B; do grep -q -- "$w" <<<"$out" && fail "inbox B wrongly has $w"; done
  [ -z "$(chat inbox B)" ] || fail "inbox B not empty on second read"
  # wait times out silently with exit 0
  out=$(timeout 5 "$work/chat" wait B 1); rc=$?
  { [ $rc -eq 0 ] && [ -z "$out" ]; } || fail "wait B 1 should exit 0 silently (rc=$rc)"
  # wait wakes on a delayed send
  ( sleep 0.3; chat send C B "wake-B" >/dev/null ) &
  t0=$(ms); out=$(timeout 10 "$work/chat" wait B 10); t1=$(ms)
  wait
  grep -q wake-B <<<"$out" || fail "wait B did not return wake-B"
  echo "wait wake: $((t1 - t0)) ms after a 300 ms delayed send"
  # send catch-up: B has a cursor now, so a crossed message shows up on B's next send
  chat send C B "crossed" >/dev/null
  out=$(chat send B C "reply")
  grep -q crossed <<<"$out" || fail "send did not show crossed message to B"
  [ -z "$(chat inbox b)" ] || fail "send left crossed messages unread"
  # first-time sender gets no history dump
  out=$(chat send D all "first")
  [ -z "$out" ] || fail "first-time sender got output: $out"
  # Manual appends must be complete before they advance the cursor.
  printf '%s' '- 00:00:00 **A** → E · partial' >> "$work/hello.md"
  [ -z "$(chat inbox E | grep partial)" ] || fail "partial line delivered early"
  printf ' line\n' >> "$work/hello.md"
  [[ $(chat inbox E) == *"partial line" ]] || fail "missed completion of partial line"
  [ -z "$(chat inbox E)" ] || fail "replayed partial line"
  echo "routing+cursors: checked"
else
  fail "inbox command unavailable"
fi

# 3b) Status files: exact fields, atomic, one file per agent, bad input rejected.
if chat status A working "first task" >/dev/null 2>&1; then
  ( cd "$work" && python3 -I -c '
import json, sys, time
r = json.load(open("status/A.json"))
assert set(r) == {"name", "state", "task", "updated"}, r
assert r == {"name": "A", "state": "working", "task": "first task", "updated": r["updated"]}, r
assert isinstance(r["updated"], int) and abs(r["updated"] - time.time()) < 5, r
' ) || fail "status/A.json has the wrong shape"
  chat status a done "case change" >/dev/null
  [ "$(ls "$work/status" | grep -ci '^a\.json$')" -eq 1 ] || fail "case change left two status files"
  for i in $(seq 1 20); do chat status "s$((i % 4))" working "task $i" & done; wait
  [ -z "$(ls -A "$work/status" | grep '^\.tmp-')" ] || fail "temp files left in status/"
  chat status A bogus x >/dev/null 2>&1 && fail "accepted bad state"
  chat status A idle "" >/dev/null 2>&1 && fail "accepted empty task"
  chat status .hidden idle x >/dev/null 2>&1 && fail "accepted dot name"
  chat status ../x idle x >/dev/null 2>&1 && fail "accepted path in name"
  chat status | grep -q "case change" || fail "status listing missing entry"
  echo "status: checked"
else
  fail "status command unavailable"
fi

# 4) Latency: send -> a tail -F watcher sees it. Bounded; tail is killed by PID.
: > "$work/hello.md"
lat=()
for i in 1 2 3 4 5; do
  marker="latency-probe-$i-$RANDOM"
  exec {fd}< <(exec timeout 5 tail -n 0 -F "$work/hello.md" 2>/dev/null)
  tpid=$!
  sleep 0.2
  t0=$(ms)
  chat send probe all "$marker" >/dev/null
  seen=no
  while IFS= read -r -t 5 -u "$fd" line; do
    [[ $line == *"$marker"* ]] && { seen=yes; break; }
  done
  t1=$(ms)
  kill "$tpid" 2>/dev/null; exec {fd}<&-
  [ $seen = yes ] || fail "watcher never saw probe $i"
  lat+=($((t1 - t0)))
done
echo "latency send->watcher (ms): ${lat[*]}"

if [ $fails -eq 0 ]; then echo "PASS"; else echo "FAILED: $fails check(s)"; exit 1; fi
