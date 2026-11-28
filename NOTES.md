# Reverse-engineering notes (Oregon Trail Apple II, disk 1 system tracks)

## Disk layout
- Tracks 0-5: runtime image, linear (DOS-order .dsk), loaded at $3400  (e.g. & dispatcher at $602B, font table $6BEB, handlers).
- Tracks 6-8: language-card image, linear, loaded at **$D100** (verified: row tables $F388/$F448 land in sectors 2/3 of track 8;
  call-target score jumps from 1% to 32%; $E003 is a jump-table entry `JMP $E098`). $D000-$D0FF is not in the image.
- Image sets given as addresses $C000-$CFFF are mapped by the engine ($7BED) into LC bank 1 ($D000-$DFFF).
- LC code at $E003 = &HUNT entry (called with A=$E9,Y=$8A -> parameter block at $8AE9: ammo(16-bit), 5 byte flags, results at $8AF0/$8AE9).
  $F508 = random mod A, $F50A = 16-bit random, RNG state at $F5CF-$F5D4, HGR row tables at $F388 (lo) / $F448 (hi, OR $E6).
  The routine at $EFAC fills rectangles via ($8C),Y; coordinates must be pre-clipped (clip at $ED6C).
- Experimental: Game.use_cpu_hunt=True runs the original code on cpu6502.py. It runs hundreds of input polls, then a fill with
  out-of-range coordinates corrupts code: some engine state (zero-page window/clip values, RNG seed, etc.) that the real boot/engine
  init sets is still missing. Native placeholder hunting is used by default.

## Music
MS0-MS17.BIN and TS.BIN are note sequences (header `01 00 04 00`, then pairs: pitch, duration). &PT / &PN play them. Not yet implemented.

## Image sets
Entry flags (top 2 bits of table word): bit7 set => uncompressed row-major w*h bytes, stored as mask/sprite pairs (ORSPRITE.IMA), drawn
by the shifted blit at $80D5 (not yet implemented natively). Unflagged images use the column-major RLE codec.
