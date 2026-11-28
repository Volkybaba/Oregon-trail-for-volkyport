import sys,itertools,collections; sys.path.insert(0,'/home/claude/otport')
from game import Game
Game.record_snaps=True
from applesoft import Stop
import scenario
from PIL import Image
def explore(prefix,cycle,max_feeds=60,steps=4000000,out='/home/claude/ot/explore.png'):
    keys=[ord(c) for c in prefix]
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=keys)
    g.it.max_steps=steps; feeds=[0]; shots=[]; it_cycle=itertools.cycle(cycle)
    def feed():
        if feeds[0]>=max_feeds: raise Stop()
        feeds[0]+=1; k=next(it_cycle); g.keys.extend(ord(c) for c in k)
        shots.append(g.scr.image())
    def feeder(gg):
        if feeds[0]>=max_feeds: return False
        feed(); return True
    g.feeder=feeder
    ou=g.usr
    def usr(it,a):
        n=int(a)
        if n==1: return 0
        if not g.keys:
            g.idle=getattr(g,'idle',0)+1
            if g.idle>50: g.idle=0; feed()
            else: return 0
        g.idle=0; return g.keys.pop(0)|0x80
    g.usr=usr; g.it.hooks['usr']=usr
    try: g.run_program('MENU')
    except Exception as e: print('STOPPED',type(e).__name__,str(e)[:300],'at line',g.it.cur_line())
    print('errors',collections.Counter((c,l) for c,l,_ in getattr(g.it,'errlog',[])).most_common(6))
    print('first err',getattr(g.it,'errlog',[None])[0]); print('unimpl',g.unimpl,'steps',g.it.steps,'feeds',feeds[0])
    print('last lines',g.it.ring[-10:])
    shots.append(g.scr.image()); return g,shots
if __name__=='__main__':
    g,shots=explore(scenario.BASE,['1',' ','1',' ','N\r',' '],max_feeds=int(sys.argv[1]) if len(sys.argv)>1 else 30)
    g.scr.image().resize((560,384)).save('/home/claude/ot/explore.png')
    n=len(shots); cols=4; rows=(n+cols-1)//cols
    S=Image.new('RGB',(cols*280,rows*192))
    for i,s in enumerate(shots[-16:]): S.paste(s,((i%cols)*280,(i//cols)*192))
    S.save('/home/claude/ot/explore_sheet.png')
