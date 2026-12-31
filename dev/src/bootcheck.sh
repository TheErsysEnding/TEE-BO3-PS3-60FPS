#!/bin/sh
# bootcheck.sh name : boots build/<name>test.self in RPCS3 without game data and asks the plugin (step 3 of make.sh alone)
S=@BO3@/src; B=@BO3@/build; T=$B/test; cd $S
tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt"; exit 1; }
cp $B/$1test.self $T/bo3/USRDIR/EBOOT.BIN; cp $B/sign/auto.sprx $T/bo3/USRDIR/tee_bo3_auto.sprx
printf 'mark hallo\nr32 e0bc98 5\nr32 e12f74 1\nr32 e0c270 2\ngpu 1\nskip 9 1\nskip 9 0\nclip 17 8 8\nclip 0 0 0\nwait 500\nrsx 10 100\nwait 300\ngpu 0\nend\n' > $T/cmd2.txt; printf 'r32 e0bc98 1\nw32 e0bc98 2\nw32 e12f74 32002d0\ncall 413a08\nend\n' > $T/bo3/USRDIR/tee_auto_start.txt
(rm -f @RPCS3_SH@/dev_hdd0/tmp/tee_*; sleep 1; for i in $(seq 1 150); do [ -f @RPCS3_SH@/dev_hdd0/tmp/tee_bo3_auto.txt ] && { cp $T/cmd2.txt @RPCS3_SH@/dev_hdd0/tmp/tee_auto.txt; break; }; sleep 0.1; done) & sh $S/test/bo3.sh ${2:-12} 4 </dev/null 2>&1 | cut -c1-160 | head -12; cat @RPCS3_SH@/dev_hdd0/tmp/tee_auto_ok.txt || echo 'PLUGIN ANTWORTET NICHT'; cat @RPCS3_SH@/dev_hdd0/tmp/tee_bo3_auto.txt | head -5
