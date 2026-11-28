import sys; sys.path.insert(0,'/home/claude/otport')
from game import Game
from applesoft import TOK
def listing(raw):
    p=0; out={}
    while p+4<=len(raw):
        nxt=raw[p]|raw[p+1]<<8
        if nxt==0: break
        ln=raw[p+2]|raw[p+3]<<8; q=p+4; s=''
        while q<len(raw) and raw[q]!=0:
            b=raw[q]; s+=(' '+TOK[b-0x80]+' ') if b>=0x80 and b-0x80<len(TOK) else chr(b&0x7f); q+=1
        out[ln]=s; p=q+1
    return out
if __name__=='__main__':
    g=Game('/home/claude/disks/Oregon_Trail_Disk_1_of_2.dsk','/home/claude/disks/Oregon_Trail_Disk_2_of_2.dsk')
    L=listing(g.getfile(sys.argv[1]))
    lo=int(sys.argv[2]) if len(sys.argv)>2 else 0; hi=int(sys.argv[3]) if len(sys.argv)>3 else 99999
    for k in sorted(L):
        if lo<=k<=hi: print(k,L[k])
