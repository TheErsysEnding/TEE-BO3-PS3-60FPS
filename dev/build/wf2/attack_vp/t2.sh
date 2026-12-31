# short tests of the version to ship (exact order of the position)
set -e
gcc -O2 -w -DSHIP -fsanitize=address,undefined -o conv2s conv2.c; gcc -O2 -w -DSHIP -c -o api_s.o api.c; gcc -O2 -w -DSHIP -fsanitize=address,undefined -fno-sanitize-recover=undefined -c -o api_ss.o api.c
g++ -O2 -w -DSHIP -o combo2s combo2.cpp api_s.o -lquadmath; g++ -O2 -w -DSHIP -fsanitize=address,undefined -fno-sanitize-recover=undefined -o fuzz2s fuzz2.cpp api_ss.o -lquadmath
export ASAN_OPTIONS=detect_leaks=0
./conv2s v19.bin ship/tab_exact5.bin ship/out.bin /dev/null new/out_dual5.bin
./chk v19.bin ship/out.bin 300 5 > ship/chk.txt || true; echo "chk: BAD or other formula: $(grep -c 'BAD\|FORMULA DIFFERS' ship/chk.txt || true)"
