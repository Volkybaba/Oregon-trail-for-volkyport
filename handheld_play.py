"""Headless autoplay using ONLY handheld buttons. Usage: python handheld_play.py [waits]"""
import sys,random; sys.path.insert(0,'/home/claude/otport')
from game import Game
Game.record_snaps=True
from applesoft import Stop
from handheld_test import Bot
import controls
SETUP=[('choose','1'),('choose','1'),('type','Sam'),('type','Ann'),('type','Bob'),('type','Cat'),('type','Dan'),('choose','Y'),('choose','2')]+[('go',None)]*8
SHOP=[('choose','1'),('btn','START'),('type','3'),('choose','2'),('btn','START'),('type','600'),('choose','3'),('btn','START'),('type','4'),
      ('choose','4'),('btn','START'),('type','5'),('choose','5'),('btn','START'),('type','3'),('type','2'),('type','2'),('choose',' ')]+[('go',None)]*3
class Auto(Bot):
    def __init__(self,steps,maxw): super().__init__(steps); self.waits=0; self.maxw=maxw; self.r=random.Random(7); self.n=0
    def __call__(self,g):
        if self.steps: return super().__call__(g)
        self.waits+=1
        if self.waits>self.maxw: return False
        m=g.mode
        if m in ('choice',):
            c=g.ime_cands; pick='N' if c==['Y','N'] else ('8' if '8' in c and self.waits%7==0 else '1')
            self.goto(g,pick); self.press(g,'A')
        elif m=='digits': self.goto(g,' '); self.press(g,'A')
        elif m=='text': 
            c=g.ime_cands
            if c==['Y','N']: self.goto(g,'N'); self.press(g,'A')
            else: self.goto(g,c[0]); self.press(g,'A'); self.press(g,'START')
        elif m=='hunt':
            for i in range(60):
                self.press(g,self.r.choice(['UP','DOWN','LEFT','RIGHT'])); self.press(g,'B') if i%11==0 else None; self.press(g,'A') if i%5==0 else None
            self.press(g,'START')
        else: self.press(g,'A')
        return True
if __name__=='__main__':
    waits=int(sys.argv[1]) if len(sys.argv)>1 else 80
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk'); g.headless=True
    bot=Auto(SETUP+SHOP,waits); g.feeder=bot; g.it.max_steps=6000000
    try: g.run_program('MENU')
    except Exception as e: print('STOPPED',type(e).__name__,str(e)[:100])
    print('presses',bot.presses,'waits',bot.waits,'errors',getattr(g.it,'errlog',[])[:3],'unimpl',g.unimpl)
    print('lines',g.it.ring[-5:],'mode',g.mode); g.scr.image().resize((560,384)).save('/home/claude/ot/hh2.png')
