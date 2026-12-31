#!/bin/sh
# rec20gfx.sh out [without]: everything for version 20: all processor parts (rec20all.sh) and the graphics parts, newest checked files.   without = names that stay out, e.g. figs,beweg
# PLUS="name@part.json ..." adds parts, FIGS / TRIM / SHADOW / FXP = other files for these
# vpregen = shorter vertex programs (vp, order exact6) with order's check of unknown figure programs; nach = programs of the post-processing + cube; fxp = effect programs (attack_fx); mask, beweg (counters for movable models), figs = own index lists of the figures; trim = sprites without their empty borders (mem); schatten = short index lists of everything that stands still in the shadow maps (shadow)
W2=@BO3@/build/wf2; L="$PLUS vpregen@$W2/attack_vp/part.json nach@$W2/attack_post/final/part.json fxp@${FXP:-$W2/attack_fx/part/part_fxp.json} mask@$W2/attack_cond/part_cd.json beweg@$W2/attack_cond/live_a.json figs@${FIGS:-$W2/attack_order_b/final/part.json} hud3d@$W2/sim/clear3d/part.json trim@${TRIM:-$W2/attack_sprite/part2/part.json} schatten@${SHADOW:-$W2/attack_shadow/part/final/part.json}"
K=""; for x in $L; do case ",$2," in *,${x%%@*},*) echo "ohne ${x%%@*}";; *) K="$K $x";; esac; done
WORDS=@BO3@/build/live/words20.json sh rec20all.sh $1 $K out=nach_join || exit 1
