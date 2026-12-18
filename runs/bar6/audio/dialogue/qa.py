#!/usr/bin/env python3
"""QA takes: duration, trimmed speech span (from alignment), Scribe transcript vs script."""
import json, os, re, sys, subprocess, urllib.request, pathlib, concurrent.futures as cf
lines = json.load(open(sys.argv[1]))
def clean(t): return re.sub(r"\[[^\]]*\]", "", t).strip()
def norm(t): return re.sub(r"[^a-z' ]", "", t.lower().replace("’","'")).split()
def stt(p):
    c = pathlib.Path(str(p).replace(".mp3", ".stt.json"))
    if c.exists(): return json.load(open(c))
    out = subprocess.run(["curl","-s","-X","POST","https://api.elevenlabs.io/v1/speech-to-text","-H",f"xi-api-key: {os.environ['ELEVENLABS_API_KEY']}",
        "-F","model_id=scribe_v1","-F","tag_audio_events=true","-F",f"file=@{p}"],capture_output=True,text=True).stdout
    d = json.loads(out); json.dump(d, open(c,"w")); return d
def one(L):
    name = L["id"] + (f"_t{L['take']}" if "take" in L else "")
    j = json.load(open(f"takes/{name}.json")); a = j["alignment"]
    chars, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    idx = [i for i,c in enumerate(chars) if c.strip() and c not in "[]"]
    # speech span ignoring tag text: find first/last char outside brackets
    inb=False; keep=[]
    for i,c in enumerate(chars):
        if c=="[": inb=True
        if not inb and c.strip(): keep.append(i)
        if c=="]": inb=False
    s0, s1 = st[keep[0]], en[keep[-1]]
    d = stt(f"takes/{name}.mp3"); txt = d.get("text","")
    ok = norm(clean(L["text"])) == norm(re.sub(r"\([^)]*\)|\[[^\]]*\]","",txt))
    return f"{name:14s} span={s0:4.2f}-{s1:4.2f} ({s1-s0:4.2f}s) {'OK ' if ok else 'XX '} script='{clean(L['text'])}' heard='{txt}'"
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(one, lines): print(r)
