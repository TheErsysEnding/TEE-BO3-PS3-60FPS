# f.sh prog from to : my disassembly (local store addresses), four per line
awk -v a=$((16#$2)) -v b=$((16#$3)) '{v=strtonum("0x" $1); if (v>=a && v<b) print}' @BO3@/build/wf2/attack_models_b/img/$1.txt | paste - - - - | expand -t 44 | cut -c1-180
