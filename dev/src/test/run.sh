#!/bin/sh
# run.sh file.self seconds [config]: stops as soon as the result file appears
tasklist | grep -qi "rpcs3" && { echo "ein RPCS3 laeuft schon, nichts gestartet"; exit 1; }
cd @RPCS3_SH@; rm -f dev_hdd0/tmp/tee_game_result.txt
if [ -n "$3" ]; then ./rpcs3.exe --no-gui --config "$3" "$1" >/dev/null 2>&1 & else ./rpcs3.exe --no-gui "$1" >/dev/null 2>&1 & fi
P=$!; i=0; while [ $i -lt $2 ] && kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); [ -f dev_hdd0/tmp/tee_game_result.txt ] && { sleep 2; break; }; done
kill $P 2>/dev/null; echo "nach $i s"; cat log/TTY.log | head -${4:-20}; cat dev_hdd0/tmp/tee_game_result.txt 2>/dev/null; ls dev_hdd0/tmp
