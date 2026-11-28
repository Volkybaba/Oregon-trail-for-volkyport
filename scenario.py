import sys; sys.path.insert(0,'/home/claude/otport')
from drive import drive
BASE="11Sam\rAnn\rBob\rCat\rDan\rY\r"+"2"+" "*8+"1\r3\r"+"2\r600\r"+"3\r4\r"+"4\r5\r"+"5\r3\r2\r2\r"+"  "
def run(extra,out='/home/claude/ot/s.png',steps=900000):
    return drive(BASE+extra,out=out,steps=steps)
if __name__=='__main__':
    g=run(sys.argv[1].encode().decode('unicode_escape') if len(sys.argv)>1 else '')
    print('unimpl',g.unimpl); print([t for t,_ in g.screen_dumps][-3:])
