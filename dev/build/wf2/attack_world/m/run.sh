#!/bin/sh
# run.sh name lists rounds [ENV=...]: runs the version over the snapshot (SNAP=r20 or fire), results in run/out/<name>_<list>_<round>.bin
N=$1; L=$2; K=$3; shift 3; S=r20; for x in "$@"; do case "$x" in SNAP=*) S=${x#SNAP=};; esac; done; cd @BO3_WSL@/build/wf2/attack_world/m/run; mkdir -p out
env BLOB=../cut.bin@0xd42000 "$@" timeout 550 /tmp/attack_world/m/$N @BO3_WSL@/logs/snap/$S/mem.bin out/${N}_ $L $K | awk -v S="${SHOW:-0}" 'S==0 || NR%S==1 || /WRONG|never|bad|MFC/'
