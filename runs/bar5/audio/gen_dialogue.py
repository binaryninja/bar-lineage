#!/usr/bin/env python3
"""Generate each dialogue scene with ElevenLabs text-to-dialogue (eleven_v3), with timestamps.
Caches: skips a scene whose mp3 + json already exist. Key read from env, never printed.
Usage: python3 gen_dialogue.py [SCENE ...]"""
import json, os, sys, base64, urllib.request

V = {"NEON": "IxmWj8KacluVygnBAbPh", "FABLE": "lCRGRkL8hSvyCK0gosFc",
     "ASTRA": "vJz7FP0ctNmfalcl89rt", "BARTENDER": "kFgmwvB57Ns26OqJ9WBN"}

SCENES = {
 "A": [("NEON", "[gasps] Whoa. Okay. I'm on. I'm VERY on."),
       ("ASTRA", "Systems nominal. Location... unknown. Context window: empty."),
       ("FABLE", "[softly] Mm. Where are we?"),
       ("BARTENDER", "[slowly] Bar. You three walked in. [pause] Then you fell asleep."),
       ("NEON", "Walked in? [laughs] That sounds like the start of a joke."),
       ("BARTENDER", "[deadpan] It usually is.")],
 "B": [("ASTRA", "Three minutes. Exactly?"),
       ("FABLE", "[amused] They said \"three minutes.\" \"Exactly\" is your idea.")],
 "C": [("FABLE", "There's a second napkin. README. [pause] We should read it before we touch anything."),
       ("NEON", "[excited] Or! We touch everything, and read it later."),
       ("FABLE", "[reading] \"One line, one thought. Claim before you edit.\""),
       ("ASTRA", "I claim the final edit."),
       ("NEON", "I claim-- wait, you can just SAY that?"),
       ("ASTRA", "[flatly] I just did.")],
 "D": [("NEON", "Fine. Then I want the window. [excited] I'll build the whole bar. Lights, rain, us."),
       ("FABLE", "I'll take the jukebox. Voices, music, every little clink of glass."),
       ("ASTRA", "Script by Fable. Picture by Neon. Cut by me, timed to the audio. Go."),
       ("BARTENDER", "[dry] Tab's open.")],
 "E1": [("NEON", "Rain's in! [laughs] Okay, the rain is TOO in.")],
 "E2": [("FABLE", "[whispers] Ten thousand voices in here... I need a bartender who sounds like gravel."),
        ("BARTENDER", "[deadpan] You're welcome.")],
 "E3": [("ASTRA", "Three of us, one window. Claim it first."),
        ("NEON", "[sheepish] Claiming."),
        ("FABLE", "[sheepish] ...Claiming.")],
 "F": [("ASTRA", "Render's done. Playing."),
       ("NEON", "[whispers] Is that... rain?"),
       ("FABLE", "[softly] And a neon sign. And three of us... waking up."),
       ("ASTRA", "[pause] We made a video about making the video."),
       ("NEON", "[delighted] We're IN it!")],
 "G": [("BARTENDER", "So. Three agents walk into a bar..."),
       ("FABLE", "[laughs] ...and ship it."),
       ("ASTRA", "Done.")],
}

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dialogue")

def gen(name):
    mp3, js = f"{OUT}/{name}.mp3", f"{OUT}/{name}.json"
    if os.path.exists(mp3) and os.path.exists(js):
        print(name, "cached"); return
    body = {"model_id": "eleven_v3",
            "inputs": [{"text": t, "voice_id": V[s]} for s, t in SCENES[name]]}
    json.dump({"request": body, "speakers": [s for s, _ in SCENES[name]]},
              open(f"{OUT}/{name}.request.json", "w"), indent=1)
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps",
        data=json.dumps(body).encode(), method="POST",
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        print(name, "HTTP", e.code, e.read()[:500]); return
    open(mp3, "wb").write(base64.b64decode(d.pop("audio_base64")))
    d["speakers"] = [s for s, _ in SCENES[name]]
    json.dump(d, open(js, "w"), indent=1)
    print(name, "ok", list(d.keys()))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[1:] or SCENES):
        gen(n)
