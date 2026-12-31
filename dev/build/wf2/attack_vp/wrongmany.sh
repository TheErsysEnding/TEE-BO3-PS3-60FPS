# many random consistent mistakes in our lists: found by the comparison (chk), refused by the proof while loading, or without any effect?
export ASAN_OPTIONS=detect_leaks=0
i=0; f=0; p=0; o=0; m=0; S=${2:-1}
while [ $i -lt $1 ]; do
  i=$((i+1)); S=$(( (S * 1103515245 + 12345) % 2147483648 )); a=$((S / 65536 % 3 + 1)); S=$(( (S * 1103515245 + 12345) % 2147483648 )); case $a in 1) n=99;; 2) n=92;; 3) n=18;; esac; b=$((S / 65536 % n)); S=$(( (S * 1103515245 + 12345) % 2147483648 )); w=$((S / 65536 % 4)); S=$(( (S * 1103515245 + 12345) % 2147483648 )); t=$((S / 65536 % 32))
  r=$(./wrongtab ship/tab_exact5.bin /tmp/m.bin $a $b $w $t); c=${r%% *}; d=$(echo "$r" | sed 's/.*number, \([0-9]*\) not.*/\1/')
  ./conv2s v19.bin /tmp/m.bin /tmp/mo.bin /dev/null > /tmp/mc.txt 2>&1; l=$(sed -n 's/^left \([0-9]*\),.*/\1/p' /tmp/mc.txt)
  if [ "$c" = 0 ] && [ "$d" = 0 ] && [ "$l" = 125 ]; then o=$((o+1)); continue; fi
  ./chk v19.bin /tmp/mo.bin 120 $i > /tmp/mk.txt 2>&1; k=$(grep -c "BAD\|FORMULA DIFFERS" /tmp/mk.txt)
  if [ "$k" -gt 0 ]; then f=$((f+1)); elif [ "$l" != 125 ]; then p=$((p+1)); else m=$((m+1)); echo "not found: list $a instruction $b word $w bit $t: $r"; fi
done
echo "$i mistakes: no formula changed $o, found by the comparison $f, refused by the proof while loading $p, formula changed but nothing found $m"
