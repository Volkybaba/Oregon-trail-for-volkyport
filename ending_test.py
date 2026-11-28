import sys,itertools; sys.path.insert(0,'/home/claude/otport')
import raft_test
from game import Game
Game.record_snaps=True
from PIL import Image
def run(feed_cycle,max_feeds=40,keys=[32,32],tc_hack=True,out='/home/claude/ot/end.png'):
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=list(keys))
    raft_test.setup(g); g.it.max_steps=6000000; shots=[]; feeds=[0]; cyc=itertools.cycle(feed_cycle); st={'n':0}
    from applesoft import Stop
    def feed():
        if feeds[0]>=max_feeds: raise Stop()
        feeds[0]+=1; g.keys.extend(ord(c) for c in next(cyc)); shots.append(g.scr.image())
    ou=g.usr
    def usr(it,a):
        n=int(a)
        if n==1: return 0
        if n==3 and tc_hack:
            st['n']+=1
            if st['n']==3: it.vars['TC']=210.0; it.vars['HP']=17.0
        if not g.keys:
            g.idle=getattr(g,'idle',0)+1
            if g.idle>40 and n!=3: g.idle=0; feed()
            elif n==3 and g.idle>2000: g.idle=0; feed()
            else: return 0
        g.idle=0; return g.keys.pop(0)|0x80
    def feeder(gg):
        if feeds[0]>=max_feeds: return False
        feed(); return True
    g.usr=usr; g.it.hooks['usr']=usr; g.feeder=feeder
    try: g.run_program('FLOAT')
    except Exception as e: print('STOPPED',type(e).__name__,str(e)[:200],'line',g.it.cur_line())
    print('errors',getattr(g.it,'errlog',[])[:3]); print('unimpl',g.unimpl,'feeds',feeds[0],'last lines',g.it.ring[-6:])
    shots.append(g.scr.image()); return g,shots
if __name__=='__main__':
    g,shots=run([' ','\r',' ',' ','\r'],max_feeds=int(sys.argv[1]) if len(sys.argv)>1 else 20)
    sh=shots[-12:]; cols=3; rows=(len(sh)+cols-1)//cols
    S=Image.new('RGB',(280*cols,192*rows))
    for i,s in enumerate(sh): S.paste(s,((i%cols)*280,(i//cols)*192))
    S.save('/home/claude/ot/end_sheet.png'); print(S.size)
