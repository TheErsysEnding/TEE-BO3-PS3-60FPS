#!/bin/sh
# boots the patched BO3 file in RPCS3 without game data; bo3.sh seconds
tasklist | grep -qi "rpcs3" && { echo "ein RPCS3 laeuft schon, nichts gestartet"; exit 1; }
T=@BO3@/build/test; cd @RPCS3_SH@; rm -f dev_hdd0/tmp/tee_*
./rpcs3.exe --no-gui --config '@BO3_B@\build\test\rpcs3_bo3.yml' '@BO3_B@\build\test\bo3\USRDIR\EBOOT.BIN' >/dev/null 2>&1 & P=$!
i=0; while [ $i -lt $1 ] && kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); done; kill $P 2>/dev/null; echo "nach $i s"; head -c 2500 log/TTY.log; echo; ls dev_hdd0/tmp
cat dev_hdd0/tmp/tee_bo3_*.txt | head -${2:-30}
grep -aE '·F|Thread terminated|access violation|cellGame(Boot|Patch|Data)Check\(|sys_process_exit\(' log/RPCS3.log | cut -c1-230 | head -12
