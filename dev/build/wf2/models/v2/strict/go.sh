#!/bin/sh
# go.sh snap kinds fd runs [name=value ..] : BLOB=blobw.bin takes the driver without the repair
cd @BO3_WSL@/build/wf2/models/v2/strict/run || exit 1
s=$1; k=$2; f=$3; n=$4; shift 4
exec ../spe $s.txt lit $k $f lit${SUF}_o.img lit${SUF}_n.img ${BLOB:-blob.bin}@d98000 $n "$@"
