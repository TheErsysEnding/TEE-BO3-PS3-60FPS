#!/bin/sh
# seq.sh runs : the job runs on an SPE that has just finished another list with the same program (the program is not loaded again)
cd @BO3_WSL@/build/wf2/models/v2/strict/run || exit 1; N=$1
for s in ${SNAPS:-r20c33 fire33}; do for p in "2 13" "13 2" "2 2" "13 13"; do set -- $p; echo "== $s list $1 after list $2"; ../spe $s.txt lit $1 ${FD:-0} lit${SUF}_o.img lit${SUF}_n.img ${BLOB:-blob.bin}@d98000 $N prev=$2 vb=${VB:-0} sw=0x3d capchk=${CAP:-0} print=${PR:-3} 2>&1 | grep -v "write outside of own blocks at\|write outside of own blocks in the game" | cut -c1-330; done; done
