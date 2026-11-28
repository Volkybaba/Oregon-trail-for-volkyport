import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
import scenario, explore
from PIL import Image
names=[]; og=Game.getfile
def gf(self,name):
    names.append(name); return og(self,name)
Game.getfile=gf
snaps=[]
oi=Game.a_IMAGE
def tr(self,it,a):
    r=oi(self,it,a)
    if any('RIVER' in n for n in names[-6:]): snaps.append((it.cur_line(),[int(x) for x in self.A(a)[:3]],self.scr.image()))
    return r
Game.a_IMAGE=tr
g,shots=explore.explore(scenario.BASE,['1',' ','1',' ','N\r',' ','2',' '],max_feeds=200)
print(len(snaps), [n for n in names if 'RIV' in n][:5])
for l,a,im in snaps[:6]: print(l,a)
if snaps:
    S=Image.new('RGB',(280*3,192*2))
    for i,(l,a,im) in enumerate(snaps[-6:]): S.paste(im,((i%3)*280,(i//3)*192))
    S.save('/home/claude/ot/river_snaps.png')
    for l,a,im in snaps:
        if l==50000 and a[0]==5: im.resize((560,384)).save('/home/claude/ot/river5.png'); break
