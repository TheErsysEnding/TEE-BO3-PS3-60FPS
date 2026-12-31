cd @BO3_WSL@/build/wf2/attack_rep/sim; S=../../../../logs/snap
r() { echo "== $*"; ./repsim "$@" -t 4 2>&1 | grep -a "words of\|numbers from\|RESULT\|unknown" | cut -c1-200; }
for b in 1 2 3 4 5; do r $S/frame2/frame.cmd -rep new_40000.tab,30011340,40000 -bad $b; done
r $S/frame3/frame.cmd -rep new_40000.tab,30011340,40000 -lamps 30011328,3001132c,30011330,30011334
r $S/frame3/frame.cmd -rep new_40000.tab,30011340,40000
