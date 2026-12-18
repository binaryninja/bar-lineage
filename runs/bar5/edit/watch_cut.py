from pathlib import Path
import time,subprocess,sys
root=Path(__file__).resolve().parents[1]
done=root/'edit/conform'
while True:
    p=subprocess.run([sys.executable,'edit/conform.py'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if p.stdout: print(p.stdout.strip(),flush=True)
    if p.returncode:
        print(p.stderr[-2000:],flush=True)
    if len(list(done.glob('S[0-9][0-9].mp4')))==42:
        break
    time.sleep(22)
