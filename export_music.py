#!/usr/bin/env python3
"""Render every tune from your own disk images to WAV files: python export_music.py disk1.dsk disk2.dsk outdir"""
import sys, os
from disk import Disk
import audio
def main(d1,d2,out):
    os.makedirs(out,exist_ok=True); disks=[Disk(d1),Disk(d2)]; table=audio.pitch_table(disks[0].image_dos())
    for i,d in enumerate(disks,1):
        for name in sorted(d.cat):
            if (name.startswith('MS') or name=='TS.BIN') and name.endswith('.BIN'):
                data=bytes(d.read(name))
                for n in range(1,(data[0] if data else 0)+1):
                    notes=audio.parse_tune(data,n,table)
                    if notes: audio.write_wav(os.path.join(out,f'd{i}_{name[:-4]}_{n}.wav'),audio.synth(notes)); print(name,n,len(notes),'notes',round(sum(d for _,d in notes),1),'s')
if __name__=='__main__': main(*sys.argv[1:4])
