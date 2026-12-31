# builds the native test programs: sh build.sh SOURCE_OF_THE_CONVERTER NAME
set -e
S=${1:-orig/vpregen.c}; N=${2:-orig}
gcc -O2 -Wall -Wno-int-to-pointer-cast -c -o vpregen_$N.o $S
gcc -O2 -Wall -Wno-int-to-pointer-cast -c -o vpconv.o ../../../src/patch/vpconv.c
for p in $3; do g++ -O2 -Wall -Wno-misleading-indentation -Wno-format-overflow -Wno-format-truncation -Wno-unused-function -o ${p}_$N $p.cpp vpregen_$N.o vpconv.o -lquadmath; done
