import sys,itertools; sys.path.insert(0,'/home/claude/otport')
from game import Game
import game as G, scenario, explore
log=[]
orig=Game.a_IMAGE
def tr(self,it,a):
    v=self.A(a); log.append((it.cur_line(),self.curset,[int(x) for x in v[:3]],it.vars.get('PN$')))
    return orig(self,it,a)
Game.a_IMAGE=tr
g,shots=explore.explore(scenario.BASE,['1',' ','1',' ','N\r',' '],max_feeds=40)
# show distinct call sites on the trail program
import collections
c=collections.Counter((l,s if isinstance(s,(int,str)) or s is None else 'T') for l,s,_,_ in log)
print(c.most_common(30))
for e in log[-40:]: print(e)
