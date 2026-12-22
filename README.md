**Discord:** https://discord.gg/5xEezr7ku | **Destek / Support:** [Ko-fi](https://ko-fi.com/volkytolky) · [Buy Me a Coffee](https://buymeacoffee.com/volkybaba) · [Patreon](https://patreon.com/volkytolky) · [YouTube](https://youtube.com/@Volkybaba)

# Oregon Trail (Apple IIe, MECC 1984) - native Python runtime  [work in progress]

Runs the ORIGINAL tokenized Applesoft BASIC from your own .dsk images on portmaster.
 the Applesoft interpreter (applesoft.py) executes the game's BASIC directly, and MECC's
custom `&` machine-code extensions are reimplemented natively (game.py + textengine.py).
No game assets are included - supply your own disk images.

## Files
- disk.py        DOS 3.3 .dsk reader
- applesoft.py   Applesoft interpreter (lexer for tokenized programs, ONERR/RESUME, FN, arrays, DATA, USR/PEEK/POKE hooks)
- varimg.py      parses VAR.BIN/PT.BIN (a raw Applesoft variable-memory snapshot) into interpreter state
- font.py        proportional hi-res font recovered from the runtime image (disk 1, tracks 0-5)
- textengine.py  window/cursor/word-wrap text engine (CL=clear screen, CR, CE, CF, CC=center ...)
- game.py        hi-res framebuffer, RLE image codec, `&` commands
- hunt.py        walk-around hunting minigame (DOS rules/timing/hitboxes, Apple sprites)
- hunt_sprites.py reads the Apple hunting sprites from the language-card image of disk 1
- gen_asm.py     annotated disassembly generator (hunting_code/*.asm)
- cpu6502.py     small 6502 core + Apple II soft switches / LC banking (used only by the experimental hunting path)
- NOTES.md       reverse-engineering notes (disk layout, LC image, music format)
- drive.py       headless driver: python drive.py 11  (feeds keys, saves a screenshot, prints errors/unimplemented cmds)
- oregon.py      launcher (finds the disks by content, picks a display backend); app.py = platform-independent main loop;
                 frontend_sdl2.py (PySDL2, for PortMaster) / frontend_pygame.py (desktop) are the thin backends (UNTESTED: neither library was available where this was written)
- controls.py / ime.py  handheld input: D-pad cycling through letters/numbers, button routing per game mode, help bar text
- hgr_rgb.py     pure-Python hi-res -> RGB conversion and the 320x240 canvas (no Pillow/numpy needed at runtime)
- build_portmaster.py  assembles the PortMaster package (Oregon Trail.sh + oregontrail/); README_PORTMASTER.md is its user guide

## Status
Playable end to end (verified with scripted keys; see proof/ and the *_test.py / explore.py scripts):
title/menu, profession, names, month, Matt's store, travel loop with landmarks and random events, river crossings,
The Dalles choice, the Columbia River raft game (FLOAT, with the &PUTP/&DPB sprite commands implemented natively),
arrival at the Willamette Valley, points screen, Oregon Top Ten (name entry + persistence), return to the main menu.
Persistence: set `Game.save_dir='saves'` to keep Top Ten / tombstone writes between runs (play.py can pass it).
Interpreter notes: Applesoft FOR/GOSUB frame semantics are replicated exactly; LOMEM: clears variables like the real thing.
Sound: music is implemented (audio.py): tunes decoded from MS*.BIN/TS.BIN with the original pitch table and timing, played through
pygame.mixer when available; `python export_music.py d1.dsk d2.dsk outdir` renders all tunes to WAV. Sound is only played when the
game's sound flag is on (menu option 4 / Ctrl-S), as in the original.
Hunting: a walk-around implementation (hunt.py, with the original Apple II sprites loaded from your disk by hunt_sprites.py) following the rules, speeds and hitboxes recovered from the DOS OREGON.EXE (hunting_code/DOS_NOTES.md: 31 s,
6 animal types with the real meat weights and terrain gating, at most 2 animals, one bullet at a time; Return = walk/stop, arrows or keypad = aim,
Space = fire) replaces the original machine-code minigame; the original runs partly on cpu6502.py - see hunting_code/HUNTING.md and
annotated listings (gen_asm.py regenerates them). Not done: faithful original hunting, sound/music (MS*.BIN),
a few minor commands (&CHIGH, &SHIGH, &AFT, &PARSE, &NOPARSE, &HT, &VT, &GTP), and the pygame front end is untested.
Raft keys: arrow keys map to Apple codes left=8, right=21, up=11, down=10.

## Handheld / PortMaster
`python3 build_portmaster.py OUTDIR` produces the PortMaster layout. The core needs only Python 3 and a display backend (PySDL2 preferred,
pygame as fallback). Input never needs a keyboard: at text/number prompts UP/DOWN cycle through the allowed characters (shown highlighted at
the cursor), A adds, B deletes, START finishes (see README_PORTMASTER.md for the full table). Headless test scripts: handheld_test.py,
handheld_play.py (button-only autoplay), explore.py, ending_test.py, raft_test.py (they use hard-coded sandbox paths to the disk images; edit them).
Measured on a PC: ~12k BASIC statements/s, hunting frame 0.5 ms, canvas build 0.6 ms.
NOT YET TESTED ON DEVICE: the SDL2 backend, audio output, and the launch script. Verify against PortMaster's current packaging rules before submitting
(port.json fields, runtime/libs availability, whether Python 3 + PySDL2 are exposed to ports on your firmware).
