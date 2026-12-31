cd @BO3_WSL@/build/wf2/attack_rep/sim; S=../../../../logs/snap
r() { echo "== $*"; ./repsim "$@" -t 4 2>&1 | grep -v "^step\|^picture start" | grep -a "table of\|words of\|numbers from\|RESULT\|OUTPUT\|calculated\|unknown\|walk:" ; }
[ -x /usr/bin/time ] && /usr/bin/time -v ./repsim $S/frame2/frame.cmd -rep new_40000.tab,30011340,40000 2>&1 | grep -a "Maximum\|Elapsed"
r $S/frame2/frame.cmd -rep new_40000.tab,30011340,40000
r $S/frame2/frame.cmd -rep new_40000.tab,30011340,40000 -lamps 30011328,3001132c,30011330,30011334
r $S/frame2/frame.cmd -rep old_40000.tab,30011340,40000 -lamps 30011328,3001132c,30011330,30011334
r $S/frame2/frame.cmd -rep old_40000.tab,30011340,40000
