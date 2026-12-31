# a key of list 24 with a chain of several blocks in the list of a lamp (28): which words of the chain does the job use?
cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
M=@BO3_WSL@/logs/snap/r20/mem.bin; K=$1; shift
POKE=$K=11300198,$(printf '%x' $((0x$K + 4)))=904 ONLY=$1 /tmp/attack_lamp/dep3 $M 1b7ef40 28 chain.txt; cat chain.txt
