#!/bin/sh
# try.sh name: everything that waits for its measurement, only to see on the PC whether the parts fit together   (NOT= names that stay out, comma separated)
V=@BO3@/build/live/v20; W1=@BO3@/build/wf1; W2=@BO3@/build/wf2
L="rays@$V/part_rays.json spefx@$W1/spe_fx/final2/part.json shcopy@$W1/spe_draw/shpatch/part.json kern@$V/part_kern.json phys@$W1/spe_phys/final/part.json np2@$V/part_np2.json ilists@$W2/models/v2/part/final3/part.json lamps@$W2/attack_lamp/part/final/part.json fxl@$W2/fx/lit/pc/part/part_marks_nd.json rep@$W2/attack_rep/final/part.json glow@$W2/attack_rep/glow1/final/part.json"
M=""; for x in $L; do case ",$NOT," in *,${x%%@*},*) ;; *) M="$M $x";; esac; done; export MORE="$M"
export FIGS=${FIGS:-$W2/attack_order4/final/part.json} SHADOW=${SHADOW:-$W2/shadow/mesh/part/final/part.json} FXP=${FXP:-$W2/post/nd/final/part.json}
sh $V/all20.sh $1
