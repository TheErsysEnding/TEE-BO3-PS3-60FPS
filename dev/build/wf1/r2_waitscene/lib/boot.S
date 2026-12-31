/* boot.S: lies in the place of a function that nobody needs any more (get32b, which is the same as get32: its first word jumps there): fetches the extension out of main memory at the start of every job.  Called from the free word 4004 over register 79 */
    .text
    .globl _start
_start:
    br     instead
    lnop
    .globl boot
boot:
    ilhu   $4,EXT_EA@h
    ila    $5,EXT_LS
    iohl   $4,EXT_EA@l
    il     $6,0
    il     $7,EXT_SIZE
    il     $8,0x40
    wrch   $ch16,$5
    wrch   $ch17,$6
    wrch   $ch18,$4
    wrch   $ch19,$7
    il     $9,1
    wrch   $ch20,$6
    il     $10,2
    wrch   $ch21,$8
    wrch   $ch22,$9
    wrch   $ch23,$10
    rdch   $2,$ch24
    sync
    br     ext_entry
_end:
    .globl _end
