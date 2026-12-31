/* stub.S: 28 words in the empty room between the constants and the data of r_draw_depth (image 15d10..15d80, local 19d10): the ways from the game's code into cut.bin.
 * Its first word is written by the patcher like a branch of the main processor from this place (bddf90) to cut_ref = cut_prog - 2070: 48000000 + distance. So the program may lie anywhere behind this one:
 * word + b8be0000 = address of cut.bin */
#include "cut.h"
        .text
        .global _start, s1, s2, s3
_start: .long   0
s1:     brsl    $0,g2ce8                /* place 2f74: first the game's function 2ce8 (placement of a fixed model), then our search */
        lqa     $2,FLAG_LS              /* 0 or ffffffc0: fewer than 64 indices are not worth the search ($83 = number) */
        and     $2,$2,$83
        brz     $2,g2f78
        br      lstat
s3:     lqa     $2,FLAG_LS              /* place 51d8 instead of 4428, $4 = number */
        and     $2,$2,$4
        brz     $2,g4428
        br      lrigid
s2:     lqa     $78,_start              /* places 3ab8 and fb58 (address of the callback): loads our code and goes there; only registers that no function uses for its arguments */
        ilhu    $76,0xb8be
        ila     $79,LS_CODE
        il      $77,0
        a       $78,$78,$76
        il      $76,SIZE
        il      $75,1
        il      $74,0x40
        wrch    $ch16,$79
        wrch    $ch17,$77
        wrch    $ch18,$78
        wrch    $ch19,$76
        wrch    $ch20,$77
        wrch    $ch21,$74
        wrch    $ch22,$75
        wrch    $ch23,$75
        rdch    $72,$ch24
        bi      $79
