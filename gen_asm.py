#!/usr/bin/env python3
"""Generate annotated disassembly listings from your own disk image: python gen_asm.py disk1.dsk outdir
 - lc_image_D100.asm : language-card image (tracks 6-8, loads at $D100): hunting engine, shared routines, tables
 - runtime_3400.asm  : runtime image (tracks 0-5, loads at $3400): & command handlers, text engine, font, tone generator"""
import sys, os, re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dis6502 import dis, T, SZ
LC_LABELS={0xE003:'HUNT_ENTRY',0xE098:'HUNT_MAIN',0xE295:'SUB_E295',0xED26:'DRAW_OBJECT',0xED6C:'CLIP_RECT',0xEDC8:'OBJ_VISIBLE?',
 0xEF1A:'DIV7',0xEF82:'FILL_ENTRY',0xEFAC:'FILL_ROWS',0xEFF8:'CLIP_X',0xF388:'HGR_ROW_LO',0xF448:'HGR_ROW_HI',0xF508:'RANDOM8',
 0xF50A:'RANDOM16',0xF56E:'RNG_NEXT',0xF5CF:'RNG_STATE',0xEE0D:'ENTITY_TABLE'}
def render(data,base,labels,out,title,datarng=()):
    lines=['; '+title,'; base address $%04X, %d bytes. Linear sweep: regions that are really data decode as junk.'%(base,len(data)),'']
    p=0; n=len(data)
    while p<n:
        a=base+p
        if a in labels: lines.append('%s:'%labels[a])
        # zero runs
        q=p
        while q<n and data[q]==0: q+=1
        if q-p>=8:
            lines.append('%04X:             .FILL %d,0'%(a,q-p)); p=q; continue
        if any(s<=a<e for s,e in datarng):
            e=min(n,next(e for s,e in datarng if s<=a<e)-base); chunk=data[p:min(p+16,e)]
            lines.append('%04X: %-24s .BYTE %s'%(a,'',','.join('$%02X'%b for b in chunk))); p+=len(chunk); continue
        op=data[p]
        if op not in T or p+SZ[T[op][1]]>n:
            lines.append('%04X: %02X          .BYTE $%02X'%(a,op,op)); p+=1; continue
        s=dis(data,base,p,p+SZ[T[op][1]],labels); lines.append(s.split('\n')[0]); p+=SZ[T[op][1]]
    open(out,'w').write('\n'.join(lines)+'\n')
def main(d1,outdir):
    img=open(d1,'rb').read(); os.makedirs(outdir,exist_ok=True)
    lc=img[6*4096:9*4096]
    render(lc,0xD100,LC_LABELS,os.path.join(outdir,'lc_image_D100.asm'),'Language-card image (disk 1 tracks 6-8). Contains the &HUNT engine (entry $E003 -> JMP $E098).',
           datarng=[(0xF388,0xF508)])
    rt=img[:0x6000]; labels={0x602B:'AMP_DISPATCH',0x6BEB:'FONT_TABLE',0x7FC8:'PITCH_TABLE',0x710A:'TEXT_ENGINE_CMD',0x7B38:'IMAGE_LOOKUP',0x7BED:'FIX_C000_ADDR',
            0x80D5:'BLIT_FLAGGED',0x8511:'BLIT_RLE',0x8A9A:'AMP_HUNT',0x8B89:'PLAY_NOTES',0x7F2B:'TONE',0x8FB5:'AMP_UIM',0x6490:'CLEAR_SCREEN'}
    render(rt,0x3400,labels,os.path.join(outdir,'runtime_3400.asm'),'Runtime image (disk 1 tracks 0-5): & dispatcher, text engine, image blitters, music.',
           datarng=[(0x6BEB,0x7B00),(0x7FC8,0x8048)])
    print('wrote',os.listdir(outdir))
if __name__=='__main__': main(*sys.argv[1:3])
