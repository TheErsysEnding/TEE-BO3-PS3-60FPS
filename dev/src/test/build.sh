#!/bin/sh
# builds the stand-in game: game_* long run, short_* short run; _mess with timers, _debug loader only
set -e
export CELL_SDK=@SDK@/cell; B=@SDK@/cell/host-win32; T=@BO3@/build/test; mkdir -p $T; cd "$(dirname "$0")"
one() { $B/ppu/bin/ppu-lv2-gcc.exe -O1 -std=gnu99 -Wall -DFRAMES=$2 game.c -o $T/$1.elf -lio_stub; $B/ppu/bin/ppu-lv2-nm.exe $T/$1.elf > $T/$1.nm; python mkcfg.py $T $1 | grep -v None || true
 for v in mess debug; do o=; [ $v = mess ] && o=--timers; (cd ..; python gen.py $T/$1.elf $T/$1_$v.elf $T/$1.json $o; mv ../build/$1_$v.* $T/; python check.py $T/$1.elf $T/$1_$v.elf $T/$1_$v.json $T/$1.json | grep 'timed'); $B/bin/make_fself.exe $T/$1_$v.elf $T/$1_$v.self; done
 (cd ..; python gen.py $T/$1.elf $T/$1_test.elf $T/$1_t.json --timers; mv ../build/$1_test.* $T/; python check.py $T/$1.elf $T/$1_test.elf $T/$1_test.json $T/$1_t.json); $B/bin/make_fself.exe $T/$1_test.elf $T/$1_test.self
 (cd ..; python gen.py $T/$1.elf $T/$1_auto.elf $T/$1_a.json --timers; mv ../build/$1_auto.* $T/; python check.py $T/$1.elf $T/$1_auto.elf $T/$1_auto.json $T/$1_a.json); $B/bin/make_fself.exe $T/$1_auto.elf $T/$1_auto.self; }
one game 2600; one short 1100
