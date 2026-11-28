import sys; sys.path.insert(0,'/home/claude/otport')
from game import *
def go(keys=None,prog='MENU',out='/home/claude/ot/run1.png',maxcalls=None):
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=keys or [])
    g.it.max_steps=200000
    try: g.run_program(prog)
    except Exception as e:
        print('STOPPED:',type(e).__name__,e); print(' at line',g.it.cur_line(),getattr(g.it,'err_detail',''))
    print('first errors',getattr(g.it,'errlog',[])[:6]); print('last lines',g.it.ring[-25:],'steps',g.it.steps); print('unimpl',g.unimpl,'snaps',[t for t,_ in g.screen_dumps][:10])
    g.scr.image().resize((560,384)).save(out); return g
if __name__=='__main__': go()
