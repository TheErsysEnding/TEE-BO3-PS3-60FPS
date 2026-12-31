#!/bin/sh
# t.sh version pictures [ENV=..]: one run of the tester (SNAP=r20 or fire)
N=$1; K=$2; shift 2; S=r20; L=23,24,25,26,27,28; for x in "$@"; do case "$x" in SNAP=*) S=${x#SNAP=};; LISTS=*) L=${x#LISTS=};; esac; done
cd @BO3_WSL@/build/wf2/attack_shadow/bench; env BLOB=b/$N/cut.bin "$@" timeout 900 /tmp/attack_shadow/$N @BO3_WSL@/logs/snap/$S/mem.bin $L $K
