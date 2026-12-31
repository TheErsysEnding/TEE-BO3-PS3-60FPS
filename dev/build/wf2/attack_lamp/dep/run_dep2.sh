# run_dep2.sh snap list ... : dependency test with the words of pick.py
cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
while [ -n "$1" ]; do V=1b7ef40; [ $1 = fire ] && V=1b7e510; WALK=walk_$1_$2.txt ONLYF=only_$1_$2.txt /tmp/attack_lamp/dep2 @BO3_WSL@/logs/snap/$1/mem.bin $V $2 dep_$1_$2.txt; shift 2; done
