#!/usr/bin/env python3
"""Assemble the PortMaster package: python3 build_portmaster.py OUTDIR  (creates OUTDIR/'Oregon Trail.sh' and OUTDIR/oregontrail/)"""
import os, sys, shutil, json, stat
HERE=os.path.dirname(os.path.abspath(__file__))
MODULES=['applesoft','disk','varimg','font','textengine','game','hunt','hunt_sprites','ime','controls','app','hgr_rgb','audio','cpu6502',
         'frontend_sdl2','frontend_pygame','oregon']
LAUNCH=r'''#!/bin/bash
# PortMaster launch script - The Oregon Trail (Apple II) native runtime
XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi
source $controlfolder/control.txt
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"
get_controls

GAMEDIR="/$directory/ports/oregontrail"
cd "$GAMEDIR"
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1

msg() { if type pm_message >/dev/null 2>&1; then pm_message "$1"; fi; echo "$1"; sleep 6; }

# you must supply your own Apple II disk images (two 140 KB files) in ports/oregontrail/disks
echo "Disk folder contents:"; ls -la "$GAMEDIR/disks" 2>&1
# count candidate disk images: any file of exactly 143360 bytes (any extension, any letter case)
NDISKS=$(find "$GAMEDIR/disks" -maxdepth 1 -type f -size 143360c 2>/dev/null | wc -l)
echo "Candidate disk images found: $NDISKS"
if [ "$NDISKS" -lt 2 ]; then
  msg "Need TWO Oregon Trail Apple II disk images (140 KB each, .dsk) in ports/oregontrail/disks - found $NDISKS"
  type pm_finish >/dev/null 2>&1 && pm_finish
  exit 1
fi

PY="$(command -v python3 || command -v python)"
if [ -z "$PY" ]; then
  msg "Python 3 was not found on this system."
  type pm_finish >/dev/null 2>&1 && pm_finish
  exit 1
fi

export PYTHONPATH="$GAMEDIR:$controlfolder/pylibs:$PYTHONPATH"
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
export PYTHONDONTWRITEBYTECODE=1

# Buttons -> keys through gptokeyb (reliable on every device); falls back to direct SDL gamepad input if gptokeyb is missing
if [ -n "$GPTOKEYB" ]; then
  export OREGON_INPUT=keys
  $GPTOKEYB "$(basename "$PY")" -c "$GAMEDIR/oregontrail.gptk" &
else
  export OREGON_INPUT=sdl
fi

echo "Using $PY"; "$PY" --version
"$PY" "$GAMEDIR/oregon.py" --disks "$GAMEDIR/disks" --saves "$GAMEDIR/saves"

type pm_finish >/dev/null 2>&1 && pm_finish
'''
PORT_JSON={"version":3,"name":"oregontrail.zip","items":["Oregon Trail.sh","oregontrail"],"items_opt":[],
 "attr":{"title":"The Oregon Trail (Apple II)","porter":"","desc":"Native Python runtime for the 1980s MECC Apple II classic. Runs the original game programs from your own disk images, with D-pad text entry.",
 "inst":"Copy your two Apple II Oregon Trail disk images (.dsk) into ports/oregontrail/disks. No game data is included.","genres":["adventure","educational"],
 "image":{"screenshot":"screenshot.png"},"rtr":False,"exp":False,"runtime":None,"reqs":[]}}
GAMEINFO='''<?xml version="1.0"?>
<gameList>
  <game>
    <path>./Oregon Trail.sh</path>
    <name>The Oregon Trail (Apple II)</name>
    <desc>Travel the Oregon Trail in the original Apple II game, rebuilt as a native runtime. Bring your own disk images.</desc>
    <image>./oregontrail/screenshot.png</image>
    <genre>Adventure</genre>
    <players>1</players>
  </game>
</gameList>
'''
GPTK='''# gptokeyb mapping for The Oregon Trail (buttons -> keys read by the game; function keys never type text)
up = up
down = down
left = left
right = right
a = enter
b = f2
x = f3
y = f4
l1 = f3
r1 = f4
start = f1
back = esc
'''
DISKS_README='''Put your two Oregon Trail (Apple II) disk images here, as .dsk files (140 KB, DOS 3.3 order). Names do not matter:
the game recognises disk 1 and disk 2 by their contents. No game data is shipped with this port.
'''
def build(out,screenshots=None):
    shutil.rmtree(out,ignore_errors=True); g=os.path.join(out,'oregontrail'); os.makedirs(os.path.join(g,'disks')); os.makedirs(os.path.join(g,'saves'))
    for m in MODULES: shutil.copy(os.path.join(HERE,m+'.py'),g)
    open(os.path.join(g,'disks','README.txt'),'w').write(DISKS_README); open(os.path.join(g,'saves','.keep'),'w').write('')
    json.dump(PORT_JSON,open(os.path.join(g,'port.json'),'w'),indent=2)
    open(os.path.join(g,'gameinfo.xml'),'w').write(GAMEINFO)
    open(os.path.join(g,'speed.txt'),'w').write('1.0\n')
    open(os.path.join(g,'oregontrail.gptk'),'w').write(GPTK)
    shutil.copy(os.path.join(HERE,'README_PORTMASTER.md'),os.path.join(g,'README.md'))
    if screenshots:
        for name,src in screenshots.items(): shutil.copy(src,os.path.join(g,name))
    sh=os.path.join(out,'Oregon Trail.sh'); open(sh,'w',newline='\n').write(LAUNCH); os.chmod(sh,os.stat(sh).st_mode|stat.S_IXUSR|stat.S_IXGRP|stat.S_IXOTH)
    return out
if __name__=='__main__':
    build(sys.argv[1],{'screenshot.png':os.path.join(HERE,'proof','screenshot.png')} if os.path.exists(os.path.join(HERE,'proof','screenshot.png')) else None)
