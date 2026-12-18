"""Place trimmed line clips on a 180 s timeline -> dialogue_stem.wav + timings.json."""
import json, re, numpy as np, librosa, soundfile as sf
ROOT="/d1/bar4/audio"; SR=48000; TOTAL=180.0; TAIL_AFTER_LAST=7.0
D=json.load(open(f"{ROOT}/lines.json"))
def clip(lid, who):
    y,_=librosa.load(f"{ROOT}/lines/{lid}_{who}.mp3", sr=SR, mono=True)
    _,(s,e)=librosa.effects.trim(y, top_db=42, frame_length=1024, hop_length=256)
    s=max(0,s-int(0.03*SR)); e=min(len(y), e+int(0.12*SR))
    return y, s, e
items=[]
for l in D["lines"]:
    whos=["neon","fable","astra"] if l["who"]=="all" else [l["who"]]
    cl=[clip(l["id"],w) for w in whos]
    dur=max(e-s for _,s,e in cl)/SR
    items.append((l,whos,cl,dur))
speech=sum(i[3] for i in items); gaps=sum(i[0]["gap"] for i in items)
budget=TOTAL-TAIL_AFTER_LAST-speech
k=budget/gaps
print(f"speech {speech:.1f}s gaps {gaps:.1f}s -> scale {k:.3f}")
out=np.zeros(int(TOTAL*SR)+SR, dtype=np.float32); t=0.0; rows=[]
for l,whos,cl,dur in items:
    t+=l["gap"]*k
    for (y,s,e),w in zip(cl,whos):
        seg=y[s:e]*(0.75 if len(whos)>1 else 1.0)
        i0=int(t*SR); out[i0:i0+len(seg)]+=seg
    # words from alignment of first voice
    a=json.load(open(f"{ROOT}/lines/{l['id']}_{whos[0]}.json"))["alignment"]
    off=t-cl[0][1]/SR
    words=[]; cur=""; ws=None; intag=False
    for ch,cs,ce in zip(a["characters"],a["character_start_times_seconds"],a["character_end_times_seconds"]):
        if ch=="[": intag=True; continue
        if ch=="]": intag=False; continue
        if intag: continue
        if ch.isspace():
            if cur.strip(): words.append({"w":cur,"start":round(ws+off,3),"end":round(we+off,3)})
            cur=""; ws=None; continue
        if ws is None: ws=cs
        cur+=ch; we=ce
    if cur.strip(): words.append({"w":cur,"start":round(ws+off,3),"end":round(we+off,3)})
    clean=re.sub(r"\s+"," ",re.sub(r"\[[^\]]*\]","",l["text"])).strip()
    rows.append({"id":l["id"],"beat":l["beat"],"speaker":("all" if len(whos)>1 else whos[0]),
                 "text":clean,"start":round(t,3),"end":round(t+dur,3),"words":words})
    t+=dur
out=out[:int(TOTAL*SR)]
peak=np.abs(out).max(); out=out/peak*0.89
sf.write(f"{ROOT}/dialogue_stem.wav", out, SR, subtype="PCM_24")
beats={}
for r in rows: beats.setdefault(r["beat"],[r["start"],r["end"]]); beats[r["beat"]][1]=r["end"]
json.dump({"fps":24,"duration":TOTAL,"sample_rate":SR,"stem":"audio/dialogue_stem.wav","beats":beats,"lines":rows},
          open(f"{ROOT}/timings.json","w"),indent=1)
print(f"last line ends {t:.2f}s")
for r in rows: print(r["id"],r["speaker"],r["start"],r["end"],r["text"][:50])
