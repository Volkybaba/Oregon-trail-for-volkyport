import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
import scenario, explore
from PIL import Image
snaps=[]
oh=Game.s_hplot
def hp(self):
    oh(self)
    if self.it.cur_line() in (50010,50030,50060): snaps.append((self.it.cur_line(),self.scr.image()))
Game.s_hplot=hp
g,shots=explore.explore(scenario.BASE,['1',' ','1',' ','N\r',' ','2',' ','1',' '],max_feeds=260)
print(len(snaps))
for tag,idx in (('fan_end',None),):
    pass
# last frame of line 50010 run, then last overall
l10=[i for i,(l,_) in enumerate(snaps) if l==50010]
if l10: snaps[l10[-1]][1].resize((560,384)).save('/home/claude/ot/river_fan.png')
if snaps: snaps[-1][1].resize((560,384)).save('/home/claude/ot/river_last.png')
