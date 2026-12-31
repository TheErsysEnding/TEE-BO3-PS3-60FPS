# full.sh: the depth job when the command memory runs out (counter of the pool set close to the limit): what does the end of the list look like?
cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
M=@BO3_WSL@/logs/snap/r20/mem.bin
echo "limit and counter now:"; 
for L in 25; do for C in 376000 372000; do P=""; [ $C != none ] && P="POKE=1a71668=$C"; env $P ONCE=1 WALK=full_${L}_$C.txt /tmp/attack_lamp/dep2 $M 1b7ef40 $L /dev/null; done; done
