# rsxsim: a calculating copy of the graphics chip for one recorded picture

Replays a recording `logs/snap/<name>/frame.cmd` from the start of the 3D picture to the end: all commands, vertices, vertex programs, clipping, triangles, depth,
stencil, alpha test, pixel programs, textures, blending, conditional drawing. One run takes 2 to 12 seconds with 4 threads. It never talks to the console.
Recordings: `frame2` (calm horde, complete), `frame3` (the same place while the minigun fires, complete), `frame1` (older, main memory above 39300000 is missing:
figures and many models are wrong there, do not use it for them).

    MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/sim/run.sh build </dev/null          (only after a change of the sources)
    MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/sim/run.sh ../../../logs/snap/frame2/frame.cmd <options> </dev/null

`run.sh` changes into build/wf2/sim, so give paths relative to it (`../fpopt/x.fp`) or as `/mnt/c/...`. From Python: `simtool.run('-skip', '15:3')` returns the text;
the recording is chosen with the environment variable SIMREC (frame1, frame2, frame3), without it frame2 is used.

## Proof: the same picture with changed programs
Every option of this group starts a second run (B) next to the unchanged one (A). After every drawing step all picture memories that were written in the step
(colour, depth, stencil, small targets) are compared; the last line is `RESULT: all picture memories are the same ...` or the number of different pixels.
A difference in a colour is given in steps of 255 (largest of the four channels), in a depth in units of the last bit of the 24.

    -fp HASH=file[,control] ...     pixel program with this hash is replaced (file = bytes as in the chip's memory: big endian, halves swapped, with the constants;
                                    control = new word for 0x1d60 in hex, only needed when the output register or KIL changes)
    -fpblob before.blob after.blob  many programs at once, form of src/fpblob.py / spe/fpotest (count, then id, control, length, weight, words); pairs with the same bytes are left out
    -vp HASH=file ...               vertex program is replaced (4 big endian words per instruction, first instruction at slot 0 of the file, last one with the END bit; jump targets either count from the start of the file or are the slots of the original program)
    -skip 15:3,7-9 16:*             leaves out draws (step:number of the draw in the step, as cmdseq.py counts them)
    -set 15:1ea8=0ffffff  -set 15:10-20:1d60=8000400    other value of a state word, for a whole step or for some draws
    -each                           compares after every draw and names the draws that make new differences (slow, but finds the place)
    -move 12:1332-1775,649-1331     two neighbouring blocks of draws of one step change places in run B (first the block that stands behind, then the one in front)
    -order 15:file                  the draws of one step in another order in run B: file = numbers of the draws (they come first, in this order; all others behind them as they were; a number may stand twice)
    -nocond                         run B ignores the conditions of the game (draws everything that a pixel counter had left out)
    -nolist 30011328,3001132c       run B does not follow these jump words of the main list: complete lists of SPE jobs are left out, with everything they set (jumpwalk.py shows where the jump words stand)
    -kept 17b0000,400000            together with -nolist: this chip memory holds in run B what run A has drawn there (a picture that is kept from the picture before)

The hashes are 64 bit FNV-1a over the bytes of the program (pixel programs with constants, up to the END bit; vertex programs over the words in the order of the
processor of this PC, see `vphash()` in simtool.py). `-list file` writes all programs of the picture with hash, pixels and instructions, `-dumpfp folder` and `-dumpvp folder` write them as files.

Examples:

    ... frame2/frame.cmd -two                                                    test of the tool: must say "the same"
    ... frame2/frame.cmd -fp f3a70cc6eb06e94b=../fpopt/weapon.fp -each           one shorter pixel program, names the draws that differ
    ... frame3/frame.cmd -set 36:304=1 -set 36:308=204 -set 36:30c=0             alpha test > 0 for step 36
    ... frame2/frame.cmd -skip 15:468 -skip 15:554                               draws outside of the picture: must say "the same"

What a proof with this tool means: run A and run B use the same calculation, so "the same" is a strong statement about programs, states and draws. The arithmetic of the
pixel programs is close to the chip but not bit exact (below), so a program that is rounded differently has to be checked in the running game as well: differences of 1 of 255
in run B can be 0 or 2 on the chip. Times are not simulated.

## Counting
    -stat name       tables name.txt, name_draws.txt (one line per draw), name.json (the same for programs)
    -statb name      the same tables for run B (what the changed programs / left-out draws cost)
    -list file       all pixel and vertex programs with their work
    -steps 8,12-20   only these steps are drawn
    -only 14:2 15:*  only these draws are drawn, everything else stays as it is in the recorded memory
    -until 20        stop after this step
    -pix 480,300     everything that happens to this pixel (all targets; -pix 480,300,f80000 only this target)
    -dump [15,45] -o folder   writes the targets after these steps as raw files; `python png.py folder` makes PNG
    -box             one line per draw: vertices behind the camera / left / right / above / below, box on the screen (noshow.py sorts them)
    -texinfo         texture units and vertex attributes of every draw
    -ids             ids0.raw / ids1.raw: number + 1 of the draw that wrote each scene pixel last (without / with blending)
    -pixels 31,36 name    every written pixel of these steps: name.pix = 64 bits per pixel (number of the triangle << 37 | x << 27 | y << 17 | colour changed << 16 | alpha << 8 | largest colour),
                     name.tri = 40 floats per triangle (words: step, draw, number of triangles, number; then 3 corners of 12: x, y, 1/w, 0, TEX0, COL0); spr1.py to spr3.py read it
    -readmask file   needs -stat; one byte per depth value from chip offset 01260000 to 023b0000: 1 = a pixel program reads it later (sunmask.py, sunhull.py read it)
    -ft n -shift x -lb x -mipsharp x -an x -lm n -am n    settings of the texture filter (only for fitting to the recording)
    -trace           with -pix: inputs and result of every instruction of the pixel program at this pixel
    -rec             compares the last contents of all picture memories with the recorded memory

Columns (pixels per step in thousands):
- vp(24), vp(63): runs of the vertex program with a cache of 24 or 63 finished vertices (first in, first out), counted per draw.
- culled = turned away; empty = no pixel centre inside or outside of the picture; drawn = the rest; px/tri = rasterized pixels per drawn triangle.
- raster: pixels inside of the triangles. in quads: the same in whole 2x2 blocks (what the chip has to calculate without any depth-cull).
- shaded: 2x2 blocks (times 4) that are left when the depth-cull is perfect with one value per 8x8 pixels. The real chip lies between "in quads" and "shaded".
- ideal: 2x2 blocks (times 4) with at least one visible pixel. visible: pixels that pass depth and stencil. killed: thrown away by KIL or alpha test although they would be visible.
- unchanged: written, but the colour in memory stays the same (alpha 0, black with additive blending ...).
- FP inst, FP tex: instructions and texture reads per shaded pixel, Mio inst = their product with "shaded".
- WORK FOR NOTHING: draws without a rasterized pixel, draws whose pixels are all hidden, with their share of the work.
- WHAT REMAINS (columns zown, zread, final in the draw lists): zown = depth values that belong to this draw at the end of its step; zread = of these, how many are read later
  by a pixel program (shadow maps; reads of helper pixels count too); final = scene pixels of this draw that nobody covers later (without blending).
- vprun: executed vertex instructions (with jumps, cache of 24). Lower limit of the time = vprun / 8 pipes / 500 MHz.

## How exact is it (option -rec, against the chip's own memory at the end of the same picture)
| target | frame2 | frame3 |
|---|---|---|
| sun shadow map 1024x2048 | 99.08 % of the values equal in every bit, over 1 unit of 2^24: 0.02 % | 99.10 %, 0.01 % |
| lamp shadow maps 4 x 512x512 | 96.3 to 98.8 % equal, over 1 unit: 0.01 to 0.62 % | the same |
| depth of the scene 01260000 | 92.8 % equal, over 1 unit: 0.00 % | 92.7 %, 0.01 % |
| pixel counters of the chip in step 12 (the game's own occlusion queries) | 1980 of 1981 equal, one differs by 1 pixel | 2025 of 2032 equal, the others by 1 to 3 pixels |
| colour cube 02e50000 | 84.4 % equal, largest difference 1 of 255 | the same |
| glow 00598000 (16 bit float) | over 1 of 255: 1.3 % (before the rounding rule below 3.8 %) | 2.3 % (4.5 %) |
| scene 009c0000 after colour correction | mean 1.44 of 255 (1.73), over 2: 12.9 %, over 8: 0.8 %, largest 96 | mean 1.45 (1.70), over 2: 13.7 %, over 8: 1.0 %, largest 89 |
| output picture 023b0000 1280x1080 | mean 0.59 (0.69), over 2: 0.5 %, over 8: 0.02 % | mean 0.60 (0.69), over 2: 0.8 %, over 8: 0.02 %, largest 22 |

Fitted to the recording: 12 bits below the pixel for the corners of the triangles, 32 bit arithmetic and the step to 16 bit cut off instead of rounding, vertex colours COL0/COL1 with
8 bits, sRGB coding at the output (0x1fec bit 0) before blending with 8 bits, mip level + 0.25.
Texture filter (since 2026-12-31 03:40, rule found by attack_rep in the recorded pictures): pictures with 8 bits per colour are read as the chip does it: place * 256 cut off, first mixed along x, then along y
(3D pictures: then along z), each step rounded to 8 bits. Tried out here on the whole picture: it is also right for the DXT formats and for the colour cube (every one of them makes both recordings fit better).
Rounding the mean of two mip levels or of the anisotropic samples too brings nothing (`-ft 23`, `-ft 39`), attack_rep's hair of 0.05 / 256 (`-shift 0.05`) is good for the edge smoothing alone, but makes the whole
picture worse, so it is off. `-ft 0` = exact filter as before; stat.txt / stat3.txt were written with it (only the columns killed / unchanged can change by a few pixels).
Not exact: the rest of the texture filter (mip level, anisotropy: the chip's way is not known), last bits of division, NRM, LG2/EX2, corner cases of slivers.
Assumed, not measured: vertex cache of 24 (63) entries first in first out; "shaded" = perfect coarse depth test in 8x8 blocks before the pixel program, no finer one.

Repaired on 2026-12-30 at 21:30 (copies of `vprog.h` that are older have both faults): a vertex program whose jump leads behind the first instruction with the END bit is
now translated completely; bit 26 (limit to 0..1) of an instruction also acts on the result of the scalar unit.

## Prices that were measured on the console (500 MHz), to turn the counts into time
corner = cycles of the vertex program / 8 units; triangle that is thrown away about 1.8 cycles; the time of a draw is the LARGEST of its parts, not the sum; joining draws brings nothing.
Depth pass (step 12, drawfit3.py, mean error 6.6 %): 92 to 95 cycles per draw with its counter + 1.1 to 1.25 per corner + 0.32 per shaded pixel. Condition 205 cycles with the reports in the main memory, 60 in the
chip's memory (mem/cmdbench.py); jump 395 cycles, call + return 900 cycles, both only when the reader of the commands has no work to hide behind (a jump behind every 16th draw costs nothing).
Clear of a colour memory without compression 8 pixels per cycle. Chip between two pictures: 0.25 to 0.28 ms, 0.18 to 0.21 of it the driver call of the flip.
In effects under fire only pixels that go through the program cost (passes and texture reads), blending and picture memory do not limit there.

## Helper scripts (Python, SIMREC chooses the recording)
    noshow.py          draws without a single pixel, by reason (behind the camera, beside the picture, too small, hidden)
    perfect.py         upper limit of all culling: leaves out every draw nobody needs and compares (3 runs)
    hidden15.py, figcond.py, pairs.py     draws of step 15 and the draws of the same surface in the depth pass, counted / visible pixels
    whohides.py, order12.py, reorder12.py other orders of the lists in the depth pass: which counters become zero
    condcal.py         what conditions and counters are worth with the measured prices; condplan.py has old, wrong prices
    seq12.py, repnum.py, numuse.py, cntcheck.py      counters of the game: order in the commands, numbers, how many are handed out, is one open around a draw
    drawtime.py, drawfit.py, drawraw.py, drawwin.py  time per draw out of the chip's time stamps in the recordings
    joincount.py, consttex.py             neighbouring surfaces that could be one draw; reads of 1x1 textures
    words.py, fpchg.py                    command words per step and how many of them set what was set already; changes of the pixel program
    clears.py, gaps.py, hud.py, hudraw.py every clear of the picture with its size; time line of the steps with the gaps between them; the small HUD pictures (step 46)
    cmdwords.py, drawpat.py step [n]      command words per step and kind, how many change nothing; what is sent for every draw of a step (patterns)
    budget.py                             corners, triangles, instructions and command words per step and kind of thing
    clearlist.py, zstate.py               every clear with the complete state it depends on; all commands of the depth culling
    cmdrange.py from to, gapcmd.py a b, between.py, syncs.py     commands between two addresses / two steps / two pictures; every wait, label and driver call of a picture
    w31/look2.py                          where the big transparent wall (step 31) changes nothing, in closed squares
    pairstate.py                          state words of the two draws of the same surface (depth pass / light pass)
    figclass.py, ordr/run2.sh, sum2.py    orders of the figures in step 15 (distance classes), pixels and instructions of every order
    coin12.py, twins.py                   surfaces of the depth pass that lie exactly on each other (counters with GREATER against GREATER OR EQUAL)
    sd.py program from to [columns]       disassembly of an SPE program of the game out of build/spe
    ppc.py from to                        the same for the main program
    stall12.py, drawfit3.py               depth pass: draws that take much longer than their work; prices out of the time stamps of the counters, over windows of several draws
    lamps.py                              shadow maps of the lamps: which lists, what can move in them, who else writes this memory
    jumpwalk.py from to, callcount.py     control words (jump, call, return) between two addresses; calls per step with the length of the called pieces (programs, bones)
    gaps2.py                              the whole time of the last complete pictures, all four slots of the marks
    spr1.py, spr2.py, spr3.py             shapes of the effect sprites (step 31, 36): how much of their area changes the picture, what other outlines would save (need -pixels)
    fxdraw.py step                        where the corners and indices of the draws of a step lie
    sunmask.py, sunhull.py                texels of the sun maps that are really read, casters that nobody needs (need -readmask)
    snap.py            class Snap: a snapshot of the main memory (logs/snap/r20, fire); findlist.py: which drawing lists are complete in it

## The game's own SPE drawing jobs on the PC (folder cond/)
`cond/mkjob.py depth|lit|bsp name [address=word ...] [+file.bin@address]` translates one drawing job of the game (with changed words or an own piece of code) to C and builds `/tmp/simcond/name` in WSL.
Start it in `cond/run`:

    [VIEW=1b7e510|1b7ef40] /tmp/simcond/name ../../../../../logs/snap/r20/mem.bin out.bin 29

29 = number of the drawing list (0 walls, 1 fixed models, 2 figures and movable models, 7 walls light map, 8 models light map, 23..28 shadows, 29 depth pass, 30). out.bin = everything the job wrote into the main
memory. It prints the run time in cycles (simple model of the SPE, good for comparing). More: SHOW=address:register.register,... prints registers each time an instruction has run,
DMA=1 lists the transfers, TRACE, LIM, PROF, LSDUMP, POKE=address=value (hex). Complete lists: snapshot r20 with VIEW=1b7e510, snapshot fire with VIEW=1b7ef40.

`cond/move/` = the part "counters and conditions for the movable models" + "movable models before the fixed ones":

    count.S, build.sh, mkmove.py          source, build, words for the patch (move.json) and for partlive (part.json: 0 game, 1 on, 2 installed but off, 3 only counters, 4 on + order, 5 off + order, 6 only the order)
    run.sh, cmpout.py                     runs old and new jobs over both snapshots with all 19 kinds of lists and compares what they write
    movecheck.py                          follows the command lists of both: same draws, same order, same state; every condition belongs to the counter of the same surface
    swap.sh, swapcheck.py, swapstate.py, swapvp.py    the same for the two words of the order
    full.sh, fullcheck.py                 the jobs with command memory that runs out
    withorder.py, run19.sh, check19.py, withtable.py  the same on the job programs of version 19 and together with order's own index lists

ATTENTION: count.S counts with GREATER as the depth pass does; the light pass draws with GREATER OR EQUAL. build/wf2/attack_cond/count2.S has the repair and is the version that counts.

`mkjob.py lit19|depth19` takes the job programs of version 19 (build/spe/new) instead of the original ones. `cond/keys2.py r20|fire` prints the fields of the sort keys of list 2,
`cond/keytest.py` tries out which of these fields the drawing jobs read.

## Two recordings of the same frozen scene
    python cmprec.py frame4 frame5 [options for the second one] [-keep]
calculates both recordings completely and compares every picture memory after every step bit by bit (sun and lamp maps, depth, scene, glow, output). For the final check of new parts: record the frozen scene once
with the parts off and once with them on (src/framedump.py, leading session), then this script. `cmprec.py frame2 frame2` must say 34 of 34 the same.

`near/` = the part "figures from near to far, before the movable models" (step 15):

    near.S, part.json                     source, places (three calls), switch word 2c9e300: 0 game, 1 near to far behind the movable models, 2 near to far before them
    t_near.py                             the game's own function that adds the surfaces of a thing, in the interpreter: old against new; writes the newly sorted lists
    near_jobs.py [build] [show]           both drawing jobs with these lists: every draw once, with the same state that its programs read
    prepass.py                            what the depth job does with the figures that it never draws

`clear3d/` = the part "small HUD pictures: clear only what was drawn" (step 46): clear3d.S, part.json (work memory 2c9e000), part_b.json (the same with 2c9e380), t_clear.py (proof in the interpreter)
`flip/` = the time between two pictures (the chip waits for the system's answer to the flip command). DO NOT START THE MEASURING PART (part_m*.json with ftimes.py): on 2026-12-31 at 03:28 it stopped the game within
2.4 seconds after mode 3 (time stamps between the driver call e944 and the start state) was switched on. Good for reading only: getpos.py + depth.py (where the read position stood in old samples), libdis.py
(functions of the graphics library in the snapshot), walk1a8.py + rep1a8.py (where the memory object of the reports is set), t_flipm.py (interpreter)

`lamp/` = the shadow maps of the lamps (step 9): they stay in the chip while nothing in their light moves. THE FORM THAT COUNTS IS build/wf2/attack_lamp/part (corrected by attack_lamp); my first form in lamp/part/
has mistakes that can be seen (movable things with several rigid parts, chains of surfaces) and must not be built in.

    chk/t_final.py [seed] [pictures]      attack_lamp's finished part in the interpreter against an oracle of its own: random changes of everything the lists are made of; a map that stays although something in it changed = WRONG
    part/keep.py karte | zahl | list      looks at the maps on the console (only the leading session)
    part/cost.py                          time on the drawing thread (model, first form)
    look.py, lists.py, keys.py, surf.py, bones.py, bmem.py, objdiff.py, cmddiff.py, full.py, wlist.py, calls.py, dyn.py, dma.sh + dmaread.py, up.py, who.py, head.py
                                          what the lists are made of and who writes it (records, keys, entries, bones, transfers of the job, callers in the program)
Proof with the simulator (both recordings): `run.sh ../../../logs/snap/frame3/frame.cmd -nolist 30011328,3001132c,30011330,30011334 -kept 17b0000,400000` = all picture memories of all later steps the same.
