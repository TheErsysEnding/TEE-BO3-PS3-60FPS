# fn.sh prog from to : SPE disassembly, one instruction per line, short
awk -v a=$((16#$2)) -v b=$((16#$3)) '{x=$1; sub(":","",x); v=strtonum("0x" x); if (v>=a && v<b) {n=""; for(i=6;i<=NF;i++) n=n" "$i; print $1 " " $2$3$4$5 n}}' $1.txt | paste - - - | expand -t 58 | cut -c1-176
