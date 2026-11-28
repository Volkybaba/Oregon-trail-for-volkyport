import sys,itertools; sys.path.insert(0,'/home/claude/otport')
from game import Game
import scenario, explore
snaps=[]
orig=Game.a_IMAGE
def tr(self,it,a):
    r=orig(self,it,a)
    if it.cur_line()==3246 and int(self.A(a)[1])>=186: snaps.append((int(self.A(a)[1]),self.scr.image()))   # after wagon drawn
    return r
Game.a_IMAGE=tr
g,shots=explore.explore(scenario.BASE,['1',' ','1',' ','N\r',' '],max_feeds=40)
print(len(snaps))
from PIL import Image
pick=snaps[-12:]
S=Image.new('RGB',(3*280,4*192))
for i,(x,im) in enumerate(pick): S.paste(im,((i%3)*280,(i//3)*192))
S.save('/home/claude/ot/frames.png')
