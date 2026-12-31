# builds the test programs and runs the short tests on the current new/vpregen.c
set -e
gcc -O2 -w -fsanitize=address,undefined -o conv2 conv2.c; gcc -O2 -w -c -o api.o api.c; gcc -O2 -w -fsanitize=address,undefined -fno-sanitize-recover=undefined -c -o api_san.o api.c
g++ -O2 -w -o combo2 combo2.cpp api.o -lquadmath; g++ -O2 -w -fsanitize=address,undefined -fno-sanitize-recover=undefined -o fuzz2 fuzz2.cpp api_san.o -lquadmath
export ASAN_OPTIONS=detect_leaks=0
for f in dual5 safe5; do ./conv2 v19.bin new/tab_$f.bin /tmp/o1 /tmp/o2 new/out_$f.bin; cmp /tmp/o1 new/out_$f.bin; cmp /tmp/o2 new/old_$f.bin; done
./combo2 v19.bin new/tab_dual5.bin 500 2
./fuzz2 v19.bin new/tab_dual5.bin 20000 1
./fuzz2 v19.bin new/tab_dual5.bin 3000 5 table
