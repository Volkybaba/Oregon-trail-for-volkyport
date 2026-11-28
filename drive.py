import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
Game.record_snaps=True
def drive(keys,prog='MENU',out='/home/claude/ot/run2.png',steps=300000,quiet=False):
    k=[ord(c) if isinstance(c,str) else c for c in keys]
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=k)
    g.it.max_steps=steps
    try: g.run_program(prog)
    except Exception as e:
        print('STOPPED:',type(e).__name__,str(e)[:200]); print(' at line',g.it.cur_line(),getattr(g.it,'err_detail',''))
    print('errors',getattr(g.it,'errlog',[])[:4]); print('lines',g.it.ring[-14:],'steps',g.it.steps)
    print('unimpl',g.unimpl, 'keys left',len(g.keys))
    g.scr.image().resize((560,384)).save(out); return g
if __name__=='__main__': drive(list(sys.argv[1]) if len(sys.argv)>1 else [])
