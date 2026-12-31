# prefetch: hints before the data is needed (2026-12-30, 18:50)

## What is there
- `part.json` / `nopool.S`: finished part `nopool` (one place, 3f046c). In READY.md.
- `insert_v1.json` (115 hints, only dcbt) and `insert_addi.json` (244 hints with li/addi into dead registers, INSTEAD of v1), plan format.
- `inplace_v1.json`, `inplace_addi.json`: the same as a recipe for hints INSIDE the functions (no jump, no copy, no game code in the file). Made and applied by `src/layout/prefetch.py`.
- `insert_noroom.json`: 59 server hints that the model confirms but that find no free nop: only for functions that are rewritten anyway.
- `superseded/`: my first lists. Do not use them, their gains were far too high.

## Measured on the console (by the leading session)
- My early list behind jumps (hs_a, 342 places): 0.19 +- 0.08 ms per picture SLOWER. Hints are not worth a jump.
- Part `pre` (16 loops, older work) took 1127 -> 195 us of waiting per picture away on main (samples before/after).
- NOT measured on the console: the lists above, and `nopool` on its own (it was in the group that gave -1.30 +- 0.13 ms without a crash).

## Proved from the code / by running it
- `nopool`: 84 cells x 5 fillings of the buffer = 420 of 420 runs equal; allpic r20c and fire: equal except 3 bytes inside the freed buffer itself. In whole pictures nobody else takes memory from this heap. Later users of the uncleared path 62d3f8 (malloc-like): argument only, not proved.
- Both lists: whole picture of main (r20c, fire) and whole server frame (r20c): 0 different bytes, all calls to the outside with equal arguments. Functions of the helper thread are not run by this; they rest on the comparison of the instructions (24485 / 42394, 0 wrong) and on 24 simulated ways per hint.
- Not possible: server frame on `fire` (stops at the instruction limit with the old program, too).

## Model (timing model of the replay agent, three settings), us per picture
| list | server | main | helper (estimate, nobody can run it) |
|---|---|---|---|
| insert_v1 | 131 .. 214 | 19 .. 33 | 28 |
| insert_addi | 352 .. 583 | 130 .. 190 | 163 |

Main places that do not run in the recorded picture: another 63 / 158 us by estimate only. If all finished parts of the others go in, 71 of 342 us (v1) and 91 of 1001 us (addi) of the single gains become useless, because those functions are replaced.
My own estimate was 2 to 8 times higher than the model. The model did not show the loss of the stubs until a taken jump cost 10 cycles and more. The dense layout was slower on the console although it looked good on paper. So: measure before taking it.

## How the lists may be used
- As the LAST step on the finished program file; make the recipe again for every new version (checksums refuse a wrong one).
- NEVER switch it on or off in the running game: instructions move, return addresses on the stacks would be wrong. Compare two program files.

## stall.py
It is wrong where it steps back through arithmetic: a sample stands at the first instruction that reads or overwrites the register of a load that has not returned. The waits at 1bd988/1bd994 (script) are a load right behind a store, no missing line. In the model 16 % of my server waits are at loads that never miss.

## Clearing and copying (sampled time, us per picture; the game has no dcbz at all)
| what | main | server | helper | draw | sound |
|---|---|---|---|---|---|
| all loops together | 967 | 730 | 328 | 158 | 116 |
| memset 953bf4 | 227 | 118 | 29 | 35 | 50 |
| memcpy 947fcc | 265 | 72 | 93 | 33 | 82 |

- 3f046c 128 KB portal walk: 78 main -> part `nopool`.
- 63c41c in 63c0c0 (animation decoder): 7872 bytes at every decode, server 81, main 33, helper 11. Largest one left; which part of the table is really read is not examined.
- 541b7c in 541ab8 (text layout): 20 KB, 26 main. Records are read only up to their number, but not proved that every field is written: do not take it without a proof. 627010 has ten callers, change the place, not the function.
- 5f3278 sound 36864 bytes 45; 428ab8 draw 27; 418dec main 32; 437e1c in 437ca0 main 19 (102400 bytes copied).
- Slow 8-byte copies: 9c0538 server 98, 15330c main 57, 14ff68 main 56, 1c890c main 49, 419c34 main 45, 41d668 main 34 (part `copy` of the scene agent takes these). Constants stored one by one: 63bdf0 server 71 + main 22, 63e720 server 57 + main 20.

## Not done
Look-ahead by hand for 5a4858 (5a4964, server 183), 1afb8c (server 174 + 163), 437560, 59a8a8, 59c3c0, 43099c / 432388 (helper 195..298 / 79..106).
