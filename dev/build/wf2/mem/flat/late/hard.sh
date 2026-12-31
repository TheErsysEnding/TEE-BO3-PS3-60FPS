# hard.sh: the hard tests of late.bin (without building): late and random transfers, failing atomic writes, others that take memory, several jobs, little memory, second run without loading the program again
export PYTHONIOENCODING=utf8 PYTHONDONTWRITEBYTECODE=1; cd @BO3@/build/wf2/mem/flat/late
cat > hard_in.sh <<'EOS'
cd @BO3_WSL@/build/wf2/mem/flat/late; i=0
for o in "late=1" "late=2 seed=3 fail=40 steal=50" "late=2 seed=4 jobs=2 steal=20 fail=20" "late=2 seed=5 jobs=3" "lim=0x220000" "lim=0x1a0000 late=1" "lim=0x184000" "times=3 late=2 seed=9" "sw=4" "mask=0xf87f"; do i=$((i+1)); for r in frame2 frame3; do
 echo "[$i $r] $o"; ./lsim @BO3_WSL@/logs/snap/$r/frame.cmd h_${i}_$r.bin 384d6500 184000 late.bin $o | tail -4 | grep -v "^counters"; done; done
EOS
MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/mem/flat/late/hard_in.sh </dev/null 2>&1 | cut -c1-260
cd ..; for f in late/h_*_frame2.bin; do python cmp.py frame2 $f off | grep -v before | sed 's/{.18.*//' | tr '\n' ' '; echo; done; for f in late/h_*_frame3.bin; do python cmp.py frame3 $f off | grep -v before | sed 's/{.18.*//' | tr '\n' ' '; echo; done; rm -f late/h_*.bin late/hard_in.sh
