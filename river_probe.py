import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
import scenario, itertools
from applesoft import Stop
from PIL import Image
g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=[ord(c) for c in scenario.BASE])
g.it.max_steps=6000000
cyc=itertools.cycle([' ','\r',' '])
n=[0]; hits=[]
orig_image=g.a_IMAGE
calls=[]
def feeder(gg):
    n[0]+=1
    if n[0]>400: return False
    gg.keys.append(ord(next(cyc))); return True
g.feeder=feeder
import applesoft
try: g.run_program('MENU')
except Exception as e: print('STOP',type(e).__name__,e)
print('steps',g.it.steps,'line',g.it.cur_line(),'PN$',g.it.vars.get('PN$'))
g.scr.image().resize((560,384)).save('/home/claude/ot/probe.png')
