import sys,random,collections; sys.path.insert(0,'/home/claude/otport')
from game import Game
import hunt
g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk'); g.headless=True
res=collections.Counter(); stuck_max=0; spawns=0; frames=[]
for seed in range(40):
    flags=[(0,0,1),(1,0,1),(1,1,0),(0,1,0)][seed%4]
    h=hunt.Hunt(g,50,flags,1,seed=seed); r=random.Random(seed); res[h.theme]+=1
    lastpos={}; still=collections.Counter(); seen=set()
    for it in range(int(hunt.HUNT_TICKS*7)):
        if it%40==0:
            for k in r.sample([ord(c) for c in '1234679 \r,.'],2)+[r.choice([10,11,8,21])]: h.key(k)
        h.step()
        for i,a in enumerate(h.slots):
            if a:
                seen.add(id(a)); pos=(round(a['x'],1),round(a['y'],1))
                still[id(a)]=still[id(a)]+1 if lastpos.get(id(a))==pos else 0
                lastpos[id(a)]=pos; stuck_max=max(stuck_max,still[id(a)])
        if it==2500 and seed<4: h.draw(); frames.append(g.scr.image())
    spawns+=len(seen)
print(res,'animals per hunt',spawns/40,'max consecutive still iterations',stuck_max)
print('carried samples',[hunt.Hunt(g,5,(1,1,1),1,seed=1).carried()])
from PIL import Image
S=Image.new('RGB',(280*4,192))
for i,f in enumerate(frames): S.paste(f,(i*280,0))
S.save('/home/claude/ot/hunt_themes.png')
