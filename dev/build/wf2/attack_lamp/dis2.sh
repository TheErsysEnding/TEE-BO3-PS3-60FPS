D=/usr/local/ps3dev/spu/bin/spu-objdump; B=@BO3_WSL@/build/wf2/attack_order4/bin
for f in skin0 skin5; do echo "== $f"; $D -D -b binary -m spu -EB --start-address=0x2100 --stop-address=0x23b0 $B/$f.bin | grep "^ *[0-9a-f]*:" | awk -F'\t' '{print $1, $3, $4}' > /tmp/attack_lamp/$f.txt; done
diff -y -W 110 /tmp/attack_lamp/skin0.txt /tmp/attack_lamp/skin5.txt | sed -n '40,175p'
