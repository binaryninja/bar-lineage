"""Cut the continuous bar animation and editorial inserts on a 24 fps frame grid."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
picture = []
cursor = 0
for name in sys.argv[1:]:
    path = Path(name).resolve().relative_to(root)
    result = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=nb_frames,r_frame_rate", "-of", "json", str(path)], text=True)
    stream = json.loads(result)["streams"][0]
    if stream["r_frame_rate"] != "24/1":
        raise ValueError(str(path) + " is not 24 fps")
    end = cursor + int(stream["nb_frames"])
    picture.append((cursor, end, str(path)))
    cursor = end
if cursor != 4320:
    raise ValueError(f"Expected 4320 frames, received {cursor}")

inserts = [
    (936,1098,"film/receipt.mp4"),
    (2273,2350,"film/claim.mp4"),
    (3054,3150,"film/timeline.mp4"),
    (4236,4320,"film/endcard.mp4"),
]
cuts=sorted({v for a,b,_ in picture+inserts for v in (a,b)})
shots=[]
for start,end in zip(cuts,cuts[1:]):
    for a,b,path in inserts+picture:
        if a<=start<end<=b:
            shots.append({"path":path,"start":(start-a)/24,"seconds":(end-start)/24})
            break
edit={"title":"Three Agents Walk Into a Bar","audio":"audio/final_mix.wav",
      "captions":"script/captions.srt","shots":shots}
(root / "film/edit.json").write_text(json.dumps(edit,indent=2)+"\n")
