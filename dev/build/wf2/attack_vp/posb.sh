for d in "" "-DWIDE" "-DFUSED" "-DWIDE -DFUSED"; do
 g++ -O2 -w -ffp-contract=off $d -o posbits posbits.cpp -lquadmath || exit 1
 echo "=== chip model: ${d:-every step rounded}"; echo "ship:"; ./posbits v19.bin ship/out.bin 400 | grep "position\|HPOS"; echo "new order (dual5):"; ./posbits v19.bin new/out_dual5.bin 200 | grep "position\|HPOS"
done
