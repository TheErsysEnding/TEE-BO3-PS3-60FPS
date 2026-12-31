# t.sh [options of lsim]: build, run both pictures, compare
export PYTHONIOENCODING=utf8 PYTHONDONTWRITEBYTECODE=1; cd @BO3@/build/wf2/mem/flat/late; rm -f late_frame2.bin late_frame3.bin
MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/mem/flat/late && sh build.sh && gcc -O2 -msse4.1 -w -o lsim lsim.c -lm && for r in frame2 frame3; do ./lsim @BO3_WSL@/logs/snap/\$r/frame.cmd late_\$r.bin 384d6500 184000 late.bin $*; done" </dev/null 2>&1 | cut -c1-230
cd ..; for r in frame2 frame3; do [ -f late/late_$r.bin ] && python cmp.py $r late/late_$r.bin off | cut -c1-200; done; cd late
