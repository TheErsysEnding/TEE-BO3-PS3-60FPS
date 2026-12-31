/* stub.S: at most 30 instructions in the dead code of r_draw_depth (image 15260..152d8, local 19260): the ways from the game's code into cut.bin */
#include "cut.h"
#ifndef BLOB
#define BLOB 0xd42000
#endif
        .text
        .global _start, s1, s2, s3
_start:
s1:     brsl    $0,g2ce8                /* place 2f74: first the game's function 2ce8 (placement of a fixed model), then our search */
        lqa     $2,FLAG_LS
        clgti   $3,$83,71               /* fewer than 24 triangles are not worth the search */
        and     $2,$2,$3
        brz     $2,g2f78
        br      lstat
s3:     lqa     $2,FLAG_LS              /* place 51d8 instead of 4428, $4 = number */
        clgti   $11,$4,71
        and     $2,$2,$11
        brz     $2,g4428
        br      lrigid
s2:     ila     $79,LS_CODE             /* places 3ab8 and fb58 (address of the callback): loads our code and goes there; only registers that no function uses for its arguments */
        ilhu    $78,BLOB@h
        iohl    $78,BLOB@l
        il      $77,0
        il      $76,SIZE
        il      $75,1
        il      $74,0x40
        il      $73,2
        wrch    $ch16,$79
        wrch    $ch17,$77
        wrch    $ch18,$78
        wrch    $ch19,$76
        wrch    $ch20,$75
        wrch    $ch21,$74
        wrch    $ch22,$73
        wrch    $ch23,$73
        rdch    $72,$ch24
        bi      $79
