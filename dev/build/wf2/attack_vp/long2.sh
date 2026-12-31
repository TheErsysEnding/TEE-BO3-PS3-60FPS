# long tests of the version to ship; $1 = seed offset, $2 = size in percent
export ASAN_OPTIONS=detect_leaks=0
S=$1; P=$2; cp fuzz2s /tmp/f2s; cp combo2s /tmp/c2s; cp ship/tab_exact5.bin /tmp/tx.bin
/tmp/f2s v19.bin /tmp/tx.bin $((1200*P)) $((S+1)) > ship/long_fuzz.txt 2>&1 &
/tmp/c2s v19.bin /tmp/tx.bin $((60*P)) $((S+2)) > ship/long_combo.txt 2>&1
/tmp/f2s v19.bin /tmp/tx.bin $((60*P)) $((S+3)) table > ship/long_table.txt 2>&1
wait; echo "done seed $S size $P" > ship/long_done.txt
