# fpload: notes (facts first, updated while I work)

## Where the templates are (proved with the snapshots r20c and fire, map zm_zod, 20:30)
- Asset pool "pixelshader" (type 7): 13afa40, 16 bytes per entry, room for 2674, used 2332 (free list at [14f283c], pool table 14f2780 + 24*type). Entry:
  +0 name ("lit_weapon.hlsl#7b985375"), +4 address of the template in main memory, +8 chip memory address (only fixed programs, else 0), +12 u16 length, +14 flags, +15 number of table entries (bit 7: fixed program)
  - flags bit 7 = packed; bits 0..6 = words of chip commands the SPE job writes for it (6 + 2 * texture coordinates)
  - length: packed: bytes in memory - 17; plain: (bytes - 20) / 4; fixed: quads - 1 (program lies in chip memory at +8, main memory holds only the 16 byte head)
- This entry is the ONLY place that knows the template (the draw jobs copy address, length and flags into the patch records ca..., word 2 = template address). So a program is exchanged by changing one entry (16 bytes, aligned): address + length + flags.
- 2332 assets: 2248 packed, 35 plain, 49 fixed. Together 2.64 MB packed, 7.83 MB unpacked, 155 instructions on average (packed ones).
- Template = 16 byte head | table | program. Head: b0 0f; b1 switches (1 = depth from the program, 8 = static jumps get resolved by the SPE job before use, 40/80 -> FP_CONTROL, 40 = 32 bit colour); b2 registers; b3 table entries; h4 interpolated inputs (0x1ff4);
  h6 program length in quads (16 byte); h8 texture coordinates in use, h10 "2D" bits, h12 centroid bits (0xb40+4i); b14 table length / 16 - 1; b15 0.
- Table of the numbers: per entry b0 = number of the constant the draw supplies (bit 7 set: the draw job starts with the value that stands in the program), b1 = places - 1, then half words: place in quads. The number at EVERY place is unknown until the draw. All other numbers in the program are final.
- `tpl.py` reads all of this (class Tpl: prog = unpacked program, con = [(constant, has start value, [places in quads])]), `dump.py` lists the assets of a snapshot, `match.py` finds the template of every finished program of a recorded picture (match.json).
- hf0 uses 109 templates, hf1 112. Every program of the steps 14 to 20, 22, 31, 36 was found (equal except for the patched numbers), apart from a few (2 to 5 % of the draws): these are the ones with static jumps (switch 8), which the SPE job resolves first. Checked with the game's own code (jres.py, jmatch.py, jmatch2.py): now every single program of steps 14 to 31 in hf0, hf1 and frame1 has its template.
- hf0/hf1 were recorded WITHOUT the shortener of version 19 (programs and register counts are those of the templates).

## Moment for the change
- 1f2f24 loads a pixel shader of a fast file; when `bl 409568` at 1f30a4 is reached the template (and for fixed programs the chip memory) is complete and nobody uses it yet: r3 = address of the entry + 4, r4 = the entry (still outside the pool). 245d98 then puts it into the pool.

## Packed form (20:12: reader and writer proved)
- `tpl.py`: unpack(bytes behind the table, size) and pack(program), write(head, table, program) -> whole template + value of the length field. Check: all 2283 templates packed again; the game's own SPE unpacker (r_shaderpatch 0x1210, machine code translated to C, `orc.py`)
  gives exactly the same programs, and every packed template has exactly the length of the original (2248 of 2248). `wtest.py` repeats it.
- Cost in the packed form (what must fit into the old place): 16 byte head of the packed part; instruction with a 4 byte code 4 bytes, + 2 bytes when its third source is not the empty default; every other instruction 17 bytes;
  an inline number with a value other than zero 2 bytes + 2 per half word that is not zero; a number that is all zero (the patched ones) costs nothing.
- Instructions WITHOUT a 4 byte code (17 bytes): any with a scale (_x2 .. _d8), and those whose fields do not occur together in the game's table (`tpl.encode(raw words)` returns None then). `tpl.pack(prog)` -> length tells whether a new program fits.
- Largest unpacked program: the SPE job has 73120 - 51200 bytes for head + table + program; the packed source is loaded to the end of the same room.

## For fpopt: the form of the hand-over (20:21)  -> `c/fpt.h`, `c/fpt.c` (unpack + pack in C, tested with all 2283 templates of both snapshots, sanitizer clean)
- `int fp_better(struct fp *p)`: see fpt.h. You get the unpacked program with the half words already in the normal order (w[0] = destination word, end = bit 0), the table of the patched numbers as it lies in the game, registers, switches, input mask, `cull`.
  You change it in place; return 1 = changed, 0 = leave it. The loader packs it again and writes it over the old template when it is not longer than the old one (IN BYTES of the packed form, see the costs above: avoid scales like _x2 when nothing is won by them, 17 instead of 4 bytes).
- Table: number and order of the entries must stay (the draw jobs deliver number i for entry i). A number that nobody needs any more keeps ONE place = `quads` (the unit behind the end of the new program): the SPE job writes it into free room there (checked in its code: room 73 KB, the packed source is no longer needed then).
  Entries with bit 7 take their start value from the program at their FIRST place, so the first place must hold the original start value. Several places of one number may become one place when you merge the instructions' numbers, new places are fine too (tabmax = room).
- Switch 8 (0a, 8a: 908 templates): the program has jumps (IF/ELSE) on numbers; the SPE job resolves them (functions 0x4360/0x3e30) after the numbers are in. How it finds them: I am looking at it.
- Building rules of the parts (src/partlive.py): C with -O2, NO constant tables, no float literals from memory, no jump tables, no static data: everything in .text or on the stack (the linker refuses .rodata/.toc/.data). Stack: the loading thread has 128 KB, 6 KB were ever used: up to about 60 KB for you.
- Programs above 700 units (4 of the map: 713, 1326, 1604, 2018) are skipped by the loader.

## State bits (20:40): all 4117 materials walked, `states.py` -> `states.json` (per pixel program: cull modes, alpha test, blend, vertex programs, techniques, techsets, materials)
- material (pool type 6, 137da40, 0x28 bytes each, 4117 of 5120 used): +0 name, +16 -> 37 bytes: index of the state entry per technique type (ff = none), +24 technique set, +36 -> state entries of 8 bytes (word 0: bits 14/15 = cull: 1 none, 2 back, 3 front; bits 11..13 alpha test; low 11 bits blend).
  technique set: +12 + 4*type -> technique (+0 name, +4 flags, +6 passes, then from +8 on 36 bytes per pass: +0 vertex declaration, +4 vertex program, +8 pixel program = pool entry).
- 2248 pixel programs belong to materials: 1981 only with back face culling, 134 only without, 133 both. Checked against the recordings: all 2715 (hf0) + 2636 (hf1) draws with a program of the first kind really have culling on (0x183c = 1, back), no exception.
- When the template is loaded the material is NOT known yet, and a material of a later file may use the program without culling. So `cull` is 0 in the first version of the loader.
- Better idea, needs no state at all: if f[SSA].x is exactly +1.0 / -1.0 on the chip, then SGT - SLT = f[SSA].x and only ONE multiplication with it is left. Please ask for a test program in REQUESTS.md (draw a front and a back face, output (x == 1.0), (x == -1.0)).

## Loader (20:29): `c/load.c` + `c/fpt.c`, part `part_null.json` (with a stand-in for fp_better that changes nothing, `c/null.c`)
- Place: 1f30a8 (a nop right behind the game's check of a new pixel program) -> `bl .fpt_load`. Everything on the stack of the loading thread (37 KB + what fp_better takes), 32 bytes of work memory: word 0 = 1 switches it off, then counters (seen, changed, bytes saved, units saved, ticks, longest).
- fpopt only has to deliver a C file with `int fp_better(struct fp *p)`; swap `c/null.c` for it in the part file. Unpack + pack cost 0.18 ms per template in the cycle model (0.4 s per map); so about 2 ms per template (6 million cycles) are left for you.
- Tested: the machine code of the part ran over all pixel programs of r20c in ppcrun (`t_load.py`): 2279 templates there and back, 0 differences, nothing else written, registers kept.
- fpt_convert checks what fp_better returns (length, table) and sets all places of patched numbers to 0 itself (they cost nothing then).
- No entry of the 48308 table entries of the map has a start value (bit 7), every place is 0 in the template. So you never see a known value there.
- Templates with switch 8: exactly two IF blocks each (`MOV.H CC, number.x` ... `IF (NE)`), condition = a patched number: lamps on or off. 908 templates, but only 30 of 579 draws in step 15, 24 of 659 in step 17, 10 of 214 in step 31. CORRECTION (21:12): these few draws are the BIG ones, see 'Static jumps' at the end. Do not leave them out.

## Stage 2: what is known about the draws of a program (21:15)  -> `c/load.c` with -DFPT_STAGE2=1, `c/load.S`, part `part_null2.json`, test `t_stage2.py`
- Stage 1 (1f30a8) stays as it is for the files that never go away (core_*, zm_common ...). Surface programs (techsetdef_lit*, techsetdef_mic*) of MAP files (flag 400: 1376 of the 2283 templates, all walls and most of the horde's figures) are only marked there (byte 15 of the head, nobody reads it) and converted at the end of the batch of files (24a868 `bl 42ff40` -> `bl .fpt_end`), when all materials are in memory.
- `fp_better` then gets `p->use` (0 in stage 1): FPU_KNOWN 1, FPU_BACK 2 (all draws remove back faces, = `cull`), FPU_OPAQUE 4 (no blending, no alpha test in any draw), FPU_ALPHA0 8 (all draws blend with SRC_ALPHA and ONE_MINUS_SRC_ALPHA or ONE: a pixel with alpha 0 leaves the picture memory as it is), FPU_TEST 16 (all draws: alpha test >= 128/255), FPU_NODEPTH 32 (no draw writes the depth).
  Map zm_zod: opaque + back 572 (88 of them write the depth), blended + back + no depth 451 , alpha test 254 (44 of them without culling) , blended with the other modes 77.
- Safe in place: files of a map are unloaded together with the map, and nothing of a new map is drawn before its batch is finished. Not safe: programs of the permanent files (a later map may use them in another way), so they never get `use`.
- Test: both snapshots, machine code in the interpreter: 1376 programs get exactly the flags that an own evaluation of all 4117 materials in Python gives (0 different), nothing else written, 0.15 ms per template for the way there and back.
- For fx (early exit at alpha 0): put your change into a function `int fp_better(struct fp *p)` that acts only when `p->use & FPU_ALPHA0`; several authors: chain them (fp_better of fpopt last). 451 of the 1376 map programs are of this kind.

## Where the numbers of a program come from (21:00): the argument list of the pass, `args.py`
- Technique: +0 name, +4 flags u16, +6 passes u16 (always 1 here), pass at +8 = 40 bytes: +0 vertex declaration, +4 vertex program, +8 pixel program, +12 four bytes = counts of the arguments (their sum), +36 -> arguments of 8 bytes: u8 type, u8 1 = pixel / 0 = vertex, u16 number (or sampler), then 4 bytes.
  Type 1: hash of a constant of the material (material +32 -> 32 bytes each: hash, 12 letters of the name, 4 floats; count = bits 4..9 of the word at +20). Type 4: constant of the engine: u16 index, u8 row, u8 rows. Type 2 / 5: texture of the material / of the engine.
- Every one of the 46491 numbers of all templates has exactly one source, the same in all techniques. 1/4 of the numbers come from the material.
- If the numbers of the material were built in (one template per template AND material numbers): 4 to 5 % fewer instructions in steps 15, 16, 17, 9 % in 18, 6 % in 19, 6.5 % in 31, 40 % in 36 (`pot3.py`, counting only; knowing ALL numbers brings nothing on top). It would need 437 programs (338 KB) for one picture; the first 100 pairs bring 88 % of it (80 KB).
  Numbers that are the same in ALL materials of the map: only the effects have them (39 % in step 36: this could be done at load time instead of on the SPEs every picture).
- 7.4 % of all calculated instructions depend on numbers only (`uni.py`): in 98 % of the pixels `MOV r, baseNormalHeight.x`, in 77 % `glossRange.y - glossRange.x`, in 42 % `NRM(sun direction)` (engine constant 43, length exactly 1 in the recordings), in 17 % five values that depend on glossRange.y alone.

## Static jumps (switch 8): 61 % of the pixel work of step 17 and 68 % of step 31 in the recording frame1 (only there; how much it is in another picture depends on the place)  (21:12)
- The programs of frame1 that fitted no template are templates with switch 8 after the SPE job has resolved the jumps. `jres.py` runs the game's own SPE code (0x4360/0x3e30) on the PC: all 4 ways of all 908 templates; every missing program was found (`jmatch.py` -> `x/jmatch.json`: hash -> template, way).
  Work in frame1 (Mio instructions, simulator): step 17 39.6 of 64.3, step 31 19.5 of 28.6, step 15 1.7 of 20.7. Biggest: techsetdef_lit_spec.hlsl#60c064b3 (191 instructions, 167,000 pixels), techsetdef_lit.hlsl#ab85134c (129, 150,000 pixels, step 31), techsetdef_lit_spec.hlsl#017754d5 (124, 34,000).
- Form, always the same (908 of 908): A | MOV.H CC, code37.x | IF (NE) { block 1 } | B | MOV.H CC, code38.x | IF (NE) { block 2 } | C.  No ELSE, no nesting. The condition is read only by the IF. Block 1 (28 to 31 instructions) = one spot light with shadow map and cookie, block 2 (34 to 39) = four point lights.
- **In all recorded pictures (hf0, hf1, frame1) all these draws go way 2: block 1 left out, block 2 taken** (code37 = 0, code38 = 1). The other ways must stay right, but their speed does not matter.
- What the job does: it copies the program and leaves out the blocks whose condition is 0; an IF becomes one FENCB, `MOV.H CC` stays (with the number behind it). So the resolved program of way 2 = A, FENCB, B, FENCB, block 2, C, unchanged and unoptimized: 6 of its instructions are dead (the shadow coordinates in front of block 1: 5 instructions that only block 1 needs, in 751 of 842 different programs) and 4 to 6 more fold away
  (H2.xyz = 0 in front of block 1 and `ADD H13, H8, H2` behind it: the only user of block 1 in 779 of 842; H4.w = 1 / 0 as "no lights" flag, `MOV.H CC, H4.w`, `MOV H1, 0`, `MOV H1, H3 (EQ)` behind block 2).
- What block 1 needs from outside besides numbers and inputs: 2 values in 702 of 842 (colour of the surface, normal), 3 in 106. Block 2: 1 value (normal) in 636, 2 in 186.
- Way to do it in place without more memory (there is no room for two programs per template: 908 templates = 1.34 MB):
  1. Read the program along way 2 as one straight program and optimize it as usual (block 2 without its IF).
  2. Put block 1 back as `MOV.H CC, code37.x; IF (NE) {...}` at a place in the finished order where its two or three outside values and the light sum are in registers: the block brings its own shadow coordinates (the 5 instructions), uses registers that are free there and adds its result to the light sum in the SAME register (then nothing has to be done when it is left out).
  3. For code38 = 0 put `MOV.H CC, code38.x; IF (EQ) { MOV lights, 0 }` behind the last instruction of block 2 (then it is calculated for nothing, but the picture is right).
  In way 2 the job then leaves two `MOV.H CC` and two FENCB (FENCB cost nothing in fpbench). Jump targets: word 2 and 3 of the IF = (quad behind the block) << 2 in units of 4 (word 2 with bit 31), see any template.

### Division of work for the templates with jumps (21:20)
**fpopt does not have to care about jumps**: `c/way.c` (finished 22:10) wraps your function. You only ever see a straight program: way 2 without IF / MOV.H CC / conditional moves, switch 8 cleared in p->sw. I only need from you
- the normal rules (patched numbers unknown, table with all entries kept),
- the spot light block stands in the straight program as ONE instruction `MAD x.xyz, normal.xyz, {number N}.xyz, light sum.xyz`, N = an extra patched number at the end of the table. It is a normal MAD with a patched number; it must stay one instruction with three results whose sources are registers or inputs (it is found again through the place of N and the components through the swizzle of N).
  If it does not survive, `fp_ways` leaves the template as it is.
Then I put the spot light back in its place (IF block, registers that are free there, numbers and places in the table).
KNOWN ERROR of way.c (found by exact.py, 22:50): in 7 to 13 `lit_backlit` templates the spot light block gets the normal that is NOT turned round on ways 1 and 3 (lamp on). exact.check() sorts such templates out; way.c itself is not repaired. Never take a template of way.c without that check.

## The way into the patch: RECIPES (22:31, decided by the leading session)
- fpopt's optimizer is much too slow for the loading thread (about 2 minutes for all templates) and what it finds has to be measured on the chip anyway. So the PC finds the better programs, and the patch holds only an EDIT SCRIPT for every winner: for each new instruction "take instruction i of the game's template, register so, components so, factors swapped ...". Without the template in the game's memory the script is worthless; no program and no number of the game is in the patch.
- `recipe.py` / `c/recipe.c`: script as a stream of small decisions, packed with adaptive chances (arithmetic coder). `mkrec.py file.pkl [only=] [room=hex] [at=hex] [work=hex]` -> `c/recdata.S` (index, start chances, scripts), `part_rec.json`. Every script is followed again in Python AND in C on the PC and has to give the new program.
- `c/recload.c`: place 24a868 (`bl 42ff40` -> `bl .rec_end`, end of a batch of files, loading thread). For every pool entry: 32 bit quick number of the head, then two check numbers over ALL bytes of the template; only a full match is changed. The result must have the check number the PC has worked out, else nothing is changed.
  A new template that is not longer goes into the old place, a longer one into the room RECROOM (the pool entry gets length first, then the address word). Another map, language or version: no match, nothing happens.
- Size: 226 bytes per program for a new order of the game's own instructions, 277 for the thin ones, 453 for fpopt's shorter calculation (28 / 26 / 27 programs, 23:52), plus 32 bytes index each, 1.2 KB chances, 6.9 KB code. Room for the longer templates 28 to 31 KB for 28 programs. 5.5 ms per program in the cycle model, once per map.
- Test `t_recload.py [r20c|fire]`: machine code of the part over all 2332 entries of a snapshot: every program with a script is exactly the wanted one, nothing else written, second pass and a map loaded again right.

## The packer (c/fpt.c, tpl.py)
- It looks for another spelling of an instruction that has a 4 byte code (factors exchanged, components that nobody reads); 258 of the 1376 templates of stage 2 come out with other bytes although nothing was changed. Proved: exact.py, 258 of 258 the same formula on every way (`x/st2sem.py`).

## Strict proof: exact.py
- Both programs become formulas over inputs, textures and unknown numbers. Same formula = the same operations on the same numbers in the same precision = the same bits on the chip. Templates with jumps: all four ways. `python exact.py file.pkl [prefix]`; as a function `exact.check([(name, old, packed, new)], 1)`.
- It does not know that unit 13 is a flat texture in some programs (takes the third coordinate as needed there): too strict, never too loose.

## Measuring in the running game
- `fpx.py`: exchanges templates of the running map (one word per program), measures single ones in the frozen picture. `take`, `make FILE`, `load`, `on`, `off`, `cost n`, `each`, `best names files`, `out`. x/live.pkl, load.pkl, old.pkl belong to the running session.
- `fb.py` (fast bench, 23:14): 8 small test draws with a time stamp of the chip behind each, behind the edge smoothing of every picture. `fb.py prefix SET`: programs cut off after every instruction.
- `search.py` (23:39): the chip as judge: variants out of `c/srch.c` / `gen.py` (order, registers, components, factors, self moves, fences; every one proved by 64 bit check numbers of the formulas), 28 per picture, about 2200 per load; hill climbing with the good changes of a round put together. `search.py list FILE`, `search.py FILE[,FILE] SECONDS`.
- Both can be tried out on the PC with FBFAKE=1 (stub in the PPE interpreter, made-up chip); such results go to x/fake/ (search.py) and mean nothing.
- Control words of a program: 1ff4 = h4 & 3f | h4 << 6 & 3ff000 | 20; b40+4i = bit i of h10 | (bit i of h12) << 4 for the coordinates in h8; 1d60 = registers << 24 | 400 | b1 & c0 | (e if b1 & 1) (proved from 429660 and the recording).
- Chip memory that is zero in all recordings: cdcda000..cdf86000 and ce0e7000..ce386000. Report numbers 256..7680 are not used by the game.

## Loading thread
- Loop 24a6d8, stack 128 KB, priority 1016. Zone index [16596a4], zones 1657750 + 80 * zone. End of a batch: 24a868 (24a86c belongs to fx's part). Unloading 248bb4 / 248238, start of a load 248bcc.

## Finished numbers of the material (versions A and B), 03:15
- What the lit programs calculate in every pixel although it hangs on the material only: h = baseNormalHeight.x, gloss = (tex * (y - x) + x) / 17 with x, y = glossRange.xy. No program of the map reads the other components of these constants (x/freechk.py: 2034 programs), the constants of the materials never change while the game runs (x/constchk.py: fire, r20, r20c, 4117 materials: only the addresses of names differ), and nobody hands noReceiveShadow (1c0239ec, in all lit materials) to a program.
- Version A (num.inplace; every material): baseNormalHeight.y = 4.015625 h, .z = 4.015625 (.5 - .5 h) - 2.015625; glossRange.z = (y - x) / 17, .w = x / 17; back faces known to be removed. 9 to 14 instructions less, the table of numbers stays the same.
- Version B (num.onecolour; gloss picture $white_gloss, $white, $gray, $black_gloss, $black or no gloss picture; 1045 of 1660 materials that have such programs): everything that hangs on the gloss number alone. Numbers (num.curve): g = clamp((tex (y - x) + x) / 17); T1 = 1.0419921875 g, T2 = .47509765625 g, T5 = .0182342529296875 g - .015625, T7 = .25 g + .75, L = 5 - 5 g, E2 = 2^(min(g, .89990234375) 17) + 2, J = min(1, g + .544921875).
  kind .04 / .01 (= k4): noReceiveShadow = ((1 - k4) T1, (1 - k4) T5 + k4 T7, (D - 1) / s, 1 / s) with D = 2 / E2, s = sqrt(D / J); baseNormalHeight.w = T2; colorTint.w = L; glossRange.zw = (kj = (1.009765625 - J) / J, g - kj tex).    kind map (strength from the specular picture): noReceiveShadow = (T1, T5, T7, T2), colorTint.w = L, glossRange.zw = (0, g), baseNormalHeight.w = 0.  A programs stay right with these numbers.
- Way in of B: own technique set (material +24): copy of 160 bytes, copies of the techniques whose program has a version B (+16 own program entry, third count +1, own argument list: the new argument 0101nnnn 1c0239ec stands in front of the first material constant with a larger hash). All 27 sets of the map have one kind each.
- Files: `num.py` (makes the programs), `x/numA.pkl`, `x/numB.pkl` (63 programs of the recorded pictures, 49 with both versions), `mkmat.py` -> `c/matdata.S` + `part_mat.json`, `c/fpmat.c` (the part), tests `t_fpmat.py` (all cases in the interpreter), `t_fpjob.py` (the game's drawing jobs over the memory it makes), `x/simab.py` (whole pictures), `matlive.py` (the same programs in the running game, without recipes).
- `jobrun.py`: r_draw_lit (35s), r_draw_lit_bsp, r_draw_lit_static_model on the memory of a snapshot with changes; records are deltas: a record holds only the numbers that differ from the record before of the same program.
- Recipes: 98 of them are 14.7 KB (150 bytes each), kind 3 of a number = "one number more than the old program has".

## Corrections
- mcall reads its numbers as HEX: all results of 'best' / 'each' before 00:09 with more than 9 versions were wrong (the "winners" of 00:01 are false). `fpx.py pick n V1 V2 ...` = right measurement of single versions with putting back.
- search.py with REAL=1 searches in the frozen picture itself (`real.py out` puts everything back after a crash).
- Free sets, materials, programs of the pools keep the addresses of things that are gone: never follow them (free list first).
