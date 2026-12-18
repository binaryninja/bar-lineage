import json,os,glob,subprocess,re,difflib,concurrent.futures as cf
K=os.environ["ELEVENLABS_API_KEY"]
D=json.load(open('/d1/bar4/audio/lines.json'))
def norm(s): return re.sub(r"[^a-z0-9 ]","",re.sub(r"\[[^\]]*\]","",s.lower()).replace('-',' ')).split()
def run(f):
    out=f"cache/stt/{os.path.basename(f)}.json"
    if not os.path.exists(out) or os.path.getmtime(out)<os.path.getmtime(f):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-H',f'xi-api-key: {K}','-F','model_id=scribe_v1','-F',f'file=@{f}'],capture_output=True)
        open(out,'wb').write(r.stdout)
    return f,json.load(open(out)).get('text','?')
files=sorted(glob.glob('lines/*.mp3'))
tx={l['id']:l['text'] for l in D['lines']}
with cf.ThreadPoolExecutor(6) as ex:
    for f,t in ex.map(run,files):
        lid=os.path.basename(f).split('_')[0]
        a,b=norm(tx[lid]),norm(t)
        r=difflib.SequenceMatcher(None,a,b).ratio()
        print(('OK ' if r>0.85 else '?? '),os.path.basename(f),round(r,2),'|',t)
