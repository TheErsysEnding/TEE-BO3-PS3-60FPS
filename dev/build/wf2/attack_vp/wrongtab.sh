gcc -O2 -w -DSHIP -c -o api_s.o api.c && g++ -O2 -w -o wrongtab wrongtab.cpp api_s.o || exit 1
export ASAN_OPTIONS=detect_leaks=0
echo "without a change:"; ./wrongtab ship/tab_exact5.bin /tmp/w.bin; cmp /tmp/w.bin ship/tab_exact5.bin && echo "same table"
found=0; all=0; none=0
# list, instruction, word, bit: constant number (word 1 bits 12..), swizzle (word 2), sign, operation, mask
for c in "1 5 1 12" "1 20 1 13" "1 33 2 8" "1 47 1 12" "1 60 2 10" "1 71 1 22" "1 80 3 14" "1 90 1 12" "2 3 2 8" "2 10 1 12" "2 22 2 22" "2 30 1 13" "2 41 2 9" "2 55 1 12" "2 63 3 15" "2 77 2 12" "2 85 1 12" "3 2 1 12" "3 8 2 8" "3 14 1 13"; do
  r=$(./wrongtab ship/tab_exact5.bin /tmp/w.bin $c); ./conv2s v19.bin /tmp/w.bin /tmp/wo.bin /dev/null > /tmp/wc.txt 2>&1; n=$(sed -n 's/^left \([0-9]*\),.*/\1/p' /tmp/wc.txt)
  ./chk v19.bin /tmp/wo.bin 120 5 > /tmp/wk.txt 2>&1; b=$(grep -c "BAD\|FORMULA DIFFERS" /tmp/wk.txt); all=$((all+1)); if [ "$b" -gt 0 ]; then found=$((found+1)); s="found ($b lines)"; elif cmp -s /tmp/wo.bin ship/out.bin; then s="same programs"; none=$((none+1)); else s="NOT FOUND"; fi; echo "list/instr/word/bit $c: $r; left $n; $s"
done; echo "$all mistakes, $found found by chk, $none without effect"
