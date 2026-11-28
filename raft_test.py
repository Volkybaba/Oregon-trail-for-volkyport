import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
Game.record_snaps=True
from PIL import Image
def setup(g,np_=3):
    m=g.it.mem; names=["Sam","Ann","Bob","Cat","Dan"][:np_]; z=1920
    for n in names:
        for ch in n: m[z]=ord(ch); z+=1
        m[z]=0; z+=1
    m[900]=np_; m[901]=48; m[902]=10; m[903]=12; m[904]=200&255; m[905]=0; m[906]=232&255; m[907]=1; m[908]=2; m[909]=4
    for i in range(5,8): m[905+i]=3
    m[913]=100; m[914]=3; m[916]=2
def run(keys,prog='FLOAT',steps=2000000,out='/home/claude/ot/raft.png',frames=None):
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk',keys=list(keys))
    setup(g); g.it.max_steps=steps; shots=[]
    ou=g.usr
    def usr(it,a):
        r=ou(it,a)
        if int(a)==3: 
            g.nframe=getattr(g,'nframe',0)+1
            if frames and g.nframe in frames: shots.append(g.scr.image())
        return r
    g.usr=usr; g.it.hooks['usr']=usr
    try: g.run_program(prog)
    except Exception as e: print('STOPPED',type(e).__name__,str(e)[:200],'line',g.it.cur_line())
    print('errors',getattr(g.it,'errlog',[])[:3]); print('lines',g.it.ring[-8:],'frames',getattr(g,'nframe',0),'unimpl',g.unimpl)
    g.scr.image().resize((560,384)).save(out); return g,shots
if __name__=='__main__':
    keys=[32,32]+[10]*3+[0x15]*2+[11]*3+[10]*4
    g,sh=run(keys,frames={5,60,120,190})
    from PIL import Image
    if sh:
        S=Image.new('RGB',(280*len(sh),192)); [S.paste(s,(i*280,0)) for i,s in enumerate(sh)]; S.save('/home/claude/ot/raft_sheet.png')
