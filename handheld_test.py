"""Headless test: play with handheld buttons only (D-pad cycling). Usage: python handheld_test.py"""
import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
Game.record_snaps=True
import controls, ime
class Bot:
    def __init__(self,steps): self.steps=list(steps); self.presses=0
    def press(self,g,b): controls.route(g,b); self.presses+=1
    def goto(self,g,ch):
        cands,idx=g.ime_cands,g.ime_idx; tgt=cands.index(ch); n=len(cands)
        while idx!=tgt:
            d=(tgt-idx)%n
            if d>=5 and d<=n-5 and d<n/2: self.press(g,'RIGHT'); idx=(idx+5)%n          # fast down
            elif (n-d)>=5 and (n-d)<=d: self.press(g,'LEFT'); idx=(idx-5)%n               # fast up
            elif d<=n-d: self.press(g,'DOWN'); idx=(idx+1)%n
            else: self.press(g,'UP'); idx=(idx-1)%n
        g.ime_idx=idx
    def __call__(self,g):
        if not self.steps: return False
        kind,arg=self.steps.pop(0)
        if kind=='choose': self.goto(g,arg); self.press(g,'A')
        elif kind=='type':
            for ch in arg:
                self.goto(g,ch); self.press(g,'A')
                if len(g.keys)>0: pass
            self.press(g,'START')
        elif kind=='btn': self.press(g,arg)
        elif kind=='go': self.press(g,'A')
        return True
if __name__=='__main__':
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk'); g.headless=True
    steps=[('choose','1'),('choose','1'),('type','Sam'),('type','Ann'),('type','Bob'),('type','Cat'),('type','Dan'),('choose','Y'),('choose','2')]
    steps+=[('go',None)]*8
    bot=Bot(steps); g.feeder=bot; g.it.max_steps=2000000
    try: g.run_program('MENU')
    except Exception as e: print('STOPPED',type(e).__name__,str(e)[:100])
    print('left steps',bot.steps[:3],'button presses',bot.presses,'| errors',getattr(g.it,'errlog',[])[:2],'| last lines',g.it.ring[-4:])
    g.scr.image().resize((560,384)).save('/home/claude/ot/hh1.png')
    print('mode now',g.mode,'names in memory:',bytes(g.it.mem[1920:1940]))
