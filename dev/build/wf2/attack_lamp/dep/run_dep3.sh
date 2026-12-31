cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
while [ -n "$1" ]; do V=1b7ef40; [ $1 = fire ] && V=1b7e510; ONLYF=eff_$1_$2.txt /tmp/attack_lamp/dep3 @BO3_WSL@/logs/snap/$1/mem.bin $V $2 sig_$1_$2.txt; shift 2; done
