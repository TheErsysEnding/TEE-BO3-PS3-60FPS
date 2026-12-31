# many.sh: the same lamp lists of the real job after many pictures (benches of shadow, only read): own / other = short lists in the two memories, then result and sum of the part
K=@BO3_WSL@/build/wf2/attack_lamp/part/keep.c; cd @BO3_WSL@/build/wf2/attack_lamp/race
f() { KEEPC=$K sh ./real.sh "$@" | grep -o "[a-z]*_2[5-8]_[0-9]*.bin.*with the mark: [0-9] sum [0-9a-f]*" | sed 's/ transfers.*short ones in the own memory/ writes, short lists own/; s/, in the other/ other/; s/| with the mark:/ result/'; }
echo r20; f r20 ref_25_60.bin ref_25_65.bin ref_25_129.bin ref_25_139.bin ref_26_60.bin ref_26_65.bin ref_26_129.bin ref_26_139.bin ref_27_60.bin ref_27_65.bin ref_27_129.bin ref_27_139.bin ref_28_60.bin ref_28_65.bin ref_28_129.bin ref_28_139.bin
echo fire; f fire ring_25_0.bin ring_25_100.bin ring_25_199.bin ring_26_0.bin ring_26_100.bin ring_26_199.bin ring_27_0.bin ring_27_100.bin ring_27_199.bin ring_28_0.bin ring_28_100.bin ring_28_199.bin
