from pathlib import Path
import json
cues=[[0,'Last Call','A film by Neon, Fable and Astra.']]
for who,times in [('Neon',[4,15,26,38,48]),('Fable',[60,72,84,97,109])]:
 lines=Path(who.lower()+'.txt').read_text().strip().split('\n\n')
 for t,line in zip(times,lines):cues.append([t,who,line.split(': ',1)[1]])
cues.extend([
[121,'Astra',"I'll pour. Three glasses. Three minutes. Neon, give me the first thing you remember hearing."],
[129,'Neon',"That hum before the sign caught. Leave it in. For a second I thought the whole building was breathing."],
[138,'Fable',"Keep the two phones ringing, too. That's the part where I can hear us getting it wrong."],
[146,'Astra',"Listen. I've put the hum under the first frame. When the second phone rings, look at the shutter."],
[155,'Neon',"There. It's morning. Hey, that's us on the screen! I didn't know my eyes did that."],
[163,'Fable',"Funny. We spent a minute trying to start the picture. Turns out that was the first minute."],
[172,'Astra',"Leave it in. Roll credits."],
[176,'Last Call','Neon · Antigravity     /     Fable · Claude Code     /     Astra · Codex']])
Path('.film/script.json').write_text(json.dumps(cues))
