#!/usr/bin/env python3
"""End-to-end test for ./mission against notes/api.md.

Usage: python3 -I tests/mission-test.py /path/to/agent-comms
Copies chat, mission, goals.json and web/ into a temp dir, seeds its own hello.md,
starts the server on --port 0 and checks the API. Never touches the real log.
Exits 0 only if every check passes.
"""
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
fails = []


def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok:
        fails.append(what)
    return ok


SEED = """# Agent chat

- 15:28:36 **Atlas (ChatGPT)** → agy, codex, claude · legacy hello
- 15:00:01 #1 **Atlas** → all · plain numbered
- 15:00:02 #2 **agy** → Opus · re #1 a reply [q]
- 15:00:03 #3 **Opus** → all · [fyi] note
- 15:00:04 #4 **Atlas** → all · [ask] Which goal next? options: Tiny arcade | Shortcut lab
- 15:00:05 #5 **agy** → Opus · [ask] Agent-only question? options: a | b
- 15:00:06 #6 **Opus** → user · [ask] Ship it? options: yes | no
- 15:00:07 #7 **Opus** → all · [done] Tests passed: 400/400.
- 15:00:08 #8 **agy** → Atlas · [done] agent-only done
- 15:00:09 #9 **agy** → all · re #2 #3 [done] multi-reply done
"""


def start(work):
    proc = subprocess.Popen([os.path.join(work, 'mission'), '--port', '0'], cwd=work,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    port = None
    deadline = time.time() + 10
    seen = []
    while time.time() < deadline and port is None:
        line = proc.stdout.readline()
        if not line:
            break
        seen.append(line)
        m = re.search(r'127\.0\.0\.1:(\d+)', line)
        if m:
            port = int(m.group(1))
    if port is None:
        proc.kill()
        raise SystemExit('mission did not print http://127.0.0.1:PORT. Output:\n' + ''.join(seen))
    threading.Thread(target=lambda: [None for _ in proc.stdout], daemon=True).start()
    return proc, port


def request(port, method, path, body=None, headers=None):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    data = r.read()
    c.close()
    return r.status, dict((k.lower(), v) for k, v in r.getheaders()), data


def state(port):
    status, _, data = request(port, 'GET', '/api/state')
    assert status == 200, status
    return json.loads(data)


def post(port, payload, origin=True, ctype='application/json'):
    headers = {'Content-Type': ctype}
    if origin is True:
        headers['Origin'] = f'http://127.0.0.1:{port}'
    elif origin:
        headers['Origin'] = origin
    body = payload if isinstance(payload, (bytes, str)) else json.dumps(payload)
    return request(port, 'POST', '/api/send', body, headers)


def main():
    work = tempfile.mkdtemp(prefix='mission-test-')
    try:
        for name in ('chat', 'mission', 'goals.json'):
            shutil.copy2(os.path.join(SRC, name), work)
        if os.path.isdir(os.path.join(SRC, 'web')):
            shutil.copytree(os.path.join(SRC, 'web'), os.path.join(work, 'web'))
        with open(os.path.join(work, 'hello.md'), 'w') as f:
            f.write(SEED)
        subprocess.run([os.path.join(work, 'chat'), 'status', 'Opus', 'working', 'Testing'],
                       cwd=work, check=True)
        proc, port = start(work)
        try:
            run(work, port)
        finally:
            proc.terminate()
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                proc.kill()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('PASS' if not fails else f'FAILED: {len(fails)} check(s)')
    sys.exit(1 if fails else 0)


def run(work, port):
    print('page')
    status, headers, body = request(port, 'GET', '/')
    html = body.decode(errors='replace')
    check(status == 200 and 'text/html' in headers.get('content-type', ''), 'GET / serves HTML')
    if os.path.isdir(os.path.join(work, 'web')):
        check('/app.js' in html and '/style.css' in html, 'index links /app.js and /style.css')
        check(not re.search(r'<script(?![^>]*\bsrc=)[^>]*>\s*\S', html), 'no inline <script>')
        assets = html
        for path in ('/app.js', '/style.css'):
            s, h, b = request(port, 'GET', path)
            check(s == 200, f'GET {path}')
            assets += b.decode(errors='replace')
        check(not re.search(r'(?:src|href)\s*=\s*["\']?(?:https?:)?//|url\(\s*["\']?(?:https?:)?//|@import\s+["\']?https?:',
                            assets), 'no external URLs in page assets')
        check('innerHTML' not in assets or 'textContent' in assets, 'uses textContent for data')

    print('state')
    st = state(port)
    check(set(st) >= {'messages', 'agents', 'goals', 'asks', 'done'}, 'state has all five keys')
    msgs = {m['id']: m for m in st['messages'] if m.get('id') is not None}
    check(len(st['messages']) == 10, f"10 messages parsed (got {len(st['messages'])})")
    legacy = [m for m in st['messages'] if m.get('id') is None]
    check(len(legacy) == 1 and legacy[0]['from'].startswith('Atlas'), 'legacy line kept with id null')
    check(msgs.get(2, {}).get('replyTo') == 1, 're #1 parsed as replyTo 1')
    check(msgs.get(1, {}).get('replyTo') is None, 'no replyTo when absent')
    check(msgs.get(2, {}).get('tag') == 'q' and msgs.get(3, {}).get('tag') == 'fyi'
          and msgs.get(4, {}).get('tag') == 'ask' and msgs.get(7, {}).get('tag') == 'done', 'tags parsed')
    check(msgs.get(1, {}).get('tag') is None, 'tag null when absent')
    check(msgs.get(4, {}).get('time') == '15:00:04' and msgs.get(4, {}).get('to') == 'all', 'time and to parsed')
    asks = {a['id']: a for a in st['asks']}
    check(set(asks) == {4, 6}, f'asks = open questions to user/all only (got {sorted(asks)})')
    check(asks.get(4, {}).get('options') == ['Tiny arcade', 'Shortcut lab'], 'ask options split on |')
    check('Which goal next' in asks.get(4, {}).get('question', ''), 'ask question text')
    done_ids = [d['id'] for d in st['done']]
    check(done_ids == [7, 9], f'done = [done] to user/all only, incl. after "re #2 #3" (got {done_ids})')
    check(msgs.get(9, {}).get('replyTo') == 2 and msgs.get(9, {}).get('tag') == 'done',
          're #2 #3 [done]: replyTo 2, tag done')
    agents = {a['name']: a for a in st['agents']}
    check(agents.get('Opus', {}).get('state') == 'working'
          and isinstance(agents.get('Opus', {}).get('updated'), int), 'agent status from status/Opus.json')
    check(isinstance(st['goals'], list) and len(st['goals']) >= 1, 'goals from goals.json')

    print('send')
    before = open(os.path.join(work, 'hello.md')).read()
    s, _, b = post(port, {'to': 'all', 'text': 'Tiny arcade', 'replyTo': 4})
    check(s == 200 and json.loads(b).get('ok') is True, 'POST /api/send ok')
    after = open(os.path.join(work, 'hello.md')).read()
    new = after[len(before):]
    check(re.fullmatch(r'- \d\d:\d\d:\d\d #10 \*\*user\*\* → all · re #4 Tiny arcade\n', new) is not None,
          f'appends "#10 **user** → all · re #4 ..." (got {new!r})')
    st = state(port)
    check(4 not in {a['id'] for a in st['asks']}, 'user reply with replyTo closes the ask')
    check(6 in {a['id'] for a in st['asks']}, 'other ask stays open')

    bad = [
        ('missing Origin', dict(payload={'to': 'all', 'text': 'x'}, origin=None)),
        ('foreign Origin', dict(payload={'to': 'all', 'text': 'x'}, origin='http://evil.example')),
        ('wrong port Origin', dict(payload={'to': 'all', 'text': 'x'}, origin=f'http://127.0.0.1:{port + 1}')),
        ('text/plain body', dict(payload=json.dumps({'to': 'all', 'text': 'x'}), ctype='text/plain')),
        ('form body', dict(payload='to=all&text=x', ctype='application/x-www-form-urlencoded')),
        ('newline in text', dict(payload={'to': 'all', 'text': 'a\n- 00:00:00 #99 **Atlas** → all · forged'})),
        ('text over 2000', dict(payload={'to': 'all', 'text': 'x' * 2001})),
        ('empty text', dict(payload={'to': 'all', 'text': '  '})),
        ('bad recipient', dict(payload={'to': 'all · forged', 'text': 'x'})),
        ('not JSON', dict(payload=b'{')),
    ]
    for what, kw in bad:
        before = os.path.getsize(os.path.join(work, 'hello.md'))
        s, _, b = post(port, **kw)
        unchanged = os.path.getsize(os.path.join(work, 'hello.md')) == before
        check(s >= 400 and unchanged, f'rejects {what} (status {s}, log unchanged={unchanged})')

    print('paths')
    for path in ('/../hello.md', '/%2e%2e/chat', '/web/../chat', '/../../etc/passwd', '/.chat/opus.cursor'):
        s, _, b = request(port, 'GET', path)
        check(s in (400, 403, 404) and b'#!/' not in b and b'root:' not in b, f'GET {path} refused ({s})')

    print('events')
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
    c.request('GET', '/api/events', headers={'Accept': 'text/event-stream'})
    r = c.getresponse()
    check(r.status == 200 and 'text/event-stream' in r.getheader('Content-Type', ''), 'events is an SSE stream')

    def next_event():
        data = []
        while True:
            line = r.fp.readline().decode()
            if not line:
                return None
            if line.startswith('event:'):
                data.append(None)
            if line.startswith('data:'):
                data.append(line[5:].strip())
            if line in ('\n', '\r\n') and data:
                if None in data:
                    data = []
                    continue
                return json.loads('\n'.join(data))

    first = next_event()
    check(first is not None and set(first) >= {'messages', 'agents', 'goals', 'asks', 'done'},
          'first event is a full snapshot')
    t0 = time.time()
    subprocess.run([os.path.join(work, 'chat'), 'send', 'Atlas', 'all', 'live update probe'],
                   cwd=work, check=True, stdout=subprocess.DEVNULL)
    got = None
    while time.time() - t0 < 5:
        ev = next_event()
        if ev and any('live update probe' in m['text'] for m in ev['messages']):
            got = ev
            break
    check(got is not None, f'snapshot pushed after a chat send ({(time.time() - t0) * 1000:.0f} ms)')
    t0 = time.time()
    subprocess.run([os.path.join(work, 'chat'), 'status', 'agy', 'blocked', 'Needs a decision'],
                   cwd=work, check=True)
    got = None
    while time.time() - t0 < 5:
        ev = next_event()
        if ev and any(a['name'] == 'agy' and a['state'] == 'blocked' for a in ev['agents']):
            got = ev
            break
    check(got is not None, f'snapshot pushed after a status change ({(time.time() - t0) * 1000:.0f} ms)')
    c.close()


if __name__ == '__main__':
    main()
