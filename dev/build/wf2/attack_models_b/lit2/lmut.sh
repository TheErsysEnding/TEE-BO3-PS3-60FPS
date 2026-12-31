#!/bin/sh
# lmut.sh : the deliberate mistakes in the driver, short form of lt.sh; the size of the driver stands in the job program, so each one gets its own
cd @BO3_WSL@/build/wf2/attack_models_b/lit2/run || exit 1
for n in lit $(cat ../mut/list.txt); do q=$(stat -c %s $n.lit); echo "== $n"; SNAPS=fire33 FDS=0 SHORT=1 PR=0 BLOB=$n.bin IMG=lit_n$q.img sh ../lt.sh 3 2>&1 | grep " x .*;\|stopped\|other content\|Segm\|does not\|only in\|another list" | grep -v "depends on unknown data in the filter\|another list 0," | sed 's/^[^:]*: *//' | cut -c1-150 | sort | uniq -c | sort -rn | head -5; done
