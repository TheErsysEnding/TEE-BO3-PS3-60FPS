# long tests of the current version (about 10 minutes)
export ASAN_OPTIONS=detect_leaks=0
cp fuzz2 fuzz_long; cp combo2 combo_long; cp new/tab_dual5.bin /tmp/td.bin; cp new/tab_safe5.bin /tmp/ts.bin
./fuzz_long v19.bin /tmp/td.bin 120000 177 > new/long_fuzz_dual5.txt 2>&1
./fuzz_long v19.bin /tmp/ts.bin 60000 178 > new/long_fuzz_safe5.txt 2>&1
./combo_long v19.bin /tmp/td.bin 6000 121 > new/long_combo_dual5.txt 2>&1
./combo_long v19.bin /tmp/ts.bin 6000 122 > new/long_combo_safe5.txt 2>&1
./fuzz_long v19.bin /tmp/ts.bin 6000 123 table > new/long_table_safe5.txt 2>&1
echo done > new/long_done.txt
