#!/bin/sh
# make.sh cfg.json name "Folder title": builds, checks, signs and boots a zombies measuring file plus the plugin
# 1 plugin + patched ELF + check, 2 signing, 3 boot in RPCS3 without game data, 4 decrypt again and compare, 5 copy to PS3/
set -e
S=@BO3@/src; B=@BO3@/build; T=$B/test; IN=${IN:-@BO3@/input/EBOOT.elf}; cd $S
(sh build_prx.sh 2>&1 | grep -iE "warn|error|undefined" || true)
python gen.py $IN $B/bo3$2.elf $1 --timers | tail -1; python check.py $IN $B/bo3$2.elf $B/bo3$2.json $1 | grep -E "ok" | cut -c1-200
python - $1 $T/cfg_$2.json <<PY
import sys, json; c = json.load(open(sys.argv[1])); c['plugin'] = '/app_home/tee_bo3_auto.sprx'; json.dump(c, open(sys.argv[2], 'w', newline='\n'), indent=1)
PY
python gen.py $IN $B/$2test.elf $T/cfg_$2.json --timers >/dev/null
# POST="script args": last step on both finished files, for example "layout/seg.py" (in.elf out.elf are put behind the script name)
if [ -n "$POST" ]; then set -- "$1" "$2" "$3"; for f in bo3$2 $2test; do python ${POST%% *} $B/$f.elf $B/$f.tmp $(echo "$POST" | cut -s -d" " -f2-); mv -f $B/$f.tmp $B/$f.elf; done; fi
cp $B/bo3$2.elf $B/sign/$2.elf; cp $B/auto.prx $B/sign/auto.prx
MSYS_NO_PATHCONV=1 timeout 80 wsl -e sh -c "cd @BO3_WSL@/build; M=/usr/local/ps3dev/bin/make_self; \$M sign/$2.elf sign/$2.self & \$M sign/auto.prx sign/auto.sprx & \$M $2test.elf $2test.self & wait" </dev/null >/dev/null 2>&1
cp $B/$2test.self $T/bo3/USRDIR/EBOOT.BIN; cp $B/sign/auto.sprx $T/bo3/USRDIR/tee_bo3_auto.sprx
printf 'mark hallo\nr32 e0bc98 5\nr32 e12f74 1\nr32 e0c270 2\ngpu 1\nskip 9 1\nskip 9 0\nclip 17 8 8\nclip 0 0 0\nrsx 10 100\nwait 300\ngpu 0\nend\n' > $T/cmd2.txt; printf 'r32 e0bc98 1\nw32 e0bc98 2\nw32 e12f74 32002d0\ncall 413a08\nend\n' > $T/bo3/USRDIR/tee_auto_start.txt
# without game data the game ends after about 4 s: send the command as soon as the plugin has written its log
(rm -f @RPCS3_SH@/dev_hdd0/tmp/tee_*; sleep 1; for i in $(seq 1 150); do [ -f @RPCS3_SH@/dev_hdd0/tmp/tee_bo3_auto.txt ] && { cp $T/cmd2.txt @RPCS3_SH@/dev_hdd0/tmp/tee_auto.txt; break; }; sleep 0.1; done) & sh $S/test/bo3.sh 12 4 </dev/null 2>&1 | cut -c1-160 | head -12; cat @RPCS3_SH@/dev_hdd0/tmp/tee_auto_ok.txt || echo 'PLUGIN ANTWORTET NICHT'; sleep 1
cd $B/sign; cp $2.self auto.sprx dec/; rm -f dec/$2.elf dec/auto.prx dec/auto.elf; tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt, nicht entschluesselt"; exit 1; }
cd @RPCS3_SH@; for n in $2.self auto.sprx; do timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/$n" </dev/null >/dev/null 2>&1 || true; done
python $S/signcheck.py $2 auto; P=@BO3@/PS3; mkdir -p "$P/$3"
cp $B/sign/$2.self "$P/$3/EBOOT.BIN"; cp $B/tee_bo3_auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto.sprx; cp $B/sign/auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto_r4.sprx
sha256sum "$P/$3/EBOOT.BIN" $P/dev_hdd0-tmp/*auto*
